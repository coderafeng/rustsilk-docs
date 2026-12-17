#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""JVM 章配图内容声明：每个主题 = gif（分步动画）+ poster（静态结构海报）。

版面手写坐标（1200x720 画布，poster 以 2x 渲染为 2400x1440）。
事实口径与正文一致：JDK 25、G1 默认、ZGC 分代、CMS 已删除。
"""
from engine import WARN, OK, ACCENT, AMBER, MUTED, INK, STYLES

# ---------------------------------------------------------------------------
# 060 垃圾收集器：三色标记漏标与 SATB（gif）+ G1 Region 世界（poster）
# ---------------------------------------------------------------------------

def _graph_boxes(a_style, b_style, c_style, root_style="dark"):
    return [
        {"id": "root", "x": 60, "y": 140, "w": 180, "h": 90, "style": root_style, "title": "GC Roots", "center": True},
        {"id": "A", "x": 360, "y": 140, "w": 160, "h": 90, "style": a_style, "title": "A", "center": True},
        {"id": "B", "x": 640, "y": 140, "w": 160, "h": 90, "style": b_style, "title": "B", "center": True},
        {"id": "C", "x": 920, "y": 140, "w": 160, "h": 90, "style": c_style, "title": "C", "center": True},
    ]


def _chain_arrows():
    return [{"from": "root", "to": "A"}, {"from": "A", "to": "B"}, {"from": "B", "to": "C"}]


GC_MARKING = {
    "gif": [
        {
            "title": "三色标记：并发标记的标准抽象",
            "sub": "标记线程与应用线程同时跑——引用图边扫边变",
            "dur": 3.0,
            "boxes": [
                {"id": "w", "x": 80, "y": 150, "w": 300, "h": 170, "style": "gray", "title": "白色 · 尚未访问",
                 "lines": ["标记结束仍白 = 垃圾"]},
                {"id": "g", "x": 450, "y": 150, "w": 300, "h": 170, "style": "amber", "title": "灰色 · 扫了一半",
                 "lines": ["自己已访问", "字段引用还没扫完"]},
                {"id": "b", "x": 820, "y": 150, "w": 300, "h": 170, "style": "dark", "title": "黑色 · 全部扫完",
                 "lines": ["自己 + 全部字段扫完", "不再回头看"]},
            ],
            "notes": [
                {"x": 80, "y": 390, "text": "漏标（错杀活对象）必须同时满足两个条件：", "bold": True, "size": 19},
                {"x": 80, "y": 435, "text": "① 应用插入了一条或多条「黑 → 白」的新引用", "size": 18, "color": WARN},
                {"x": 80, "y": 475, "text": "② 应用删除了全部「灰 → 白」的直接或间接引用", "size": 18, "color": WARN},
                {"x": 80, "y": 535, "text": "此时白对象再无灰色路径可达，标记结束被判死——它明明刚被黑对象引用，是活的。", "size": 17},
                {"x": 80, "y": 580, "text": "反过来「多标」只是浮动垃圾：本轮少回收，下轮再收，无害。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "初始引用图：从 GC Roots 出发",
            "sub": "例：Roots → A → B → C，标记开始前全白",
            "dur": 2.6,
            "boxes": _graph_boxes("gray", "gray", "gray"),
            "arrows": _chain_arrows(),
            "notes": [
                {"x": 80, "y": 330, "text": "白色 = 尚未访问：A / B / C 此刻都是白对象。", "size": 18},
                {"x": 80, "y": 375, "text": "标记沿引用链推进：Roots → A → B → C。", "size": 18},
                {"x": 80, "y": 440, "text": "与此同时，应用线程还在改引用——这正是并发标记的风险来源。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "标记推进：A 已黑，B 正灰",
            "sub": "黑色不再回头看；灰色是「待扫字段」的欠账",
            "dur": 2.8,
            "boxes": _graph_boxes("dark", "amber", "gray"),
            "arrows": _chain_arrows(),
            "notes": [
                {"x": 80, "y": 330, "text": "A 黑：自己与字段都扫完，标记线程不会再碰它。", "size": 18},
                {"x": 80, "y": 375, "text": "B 灰：自己已访问，字段 B.f（指向 C）还没扫。", "size": 18},
                {"x": 80, "y": 420, "text": "C 白：还在等 B 的字段扫描把它摸到。", "size": 18},
            ],
        },
        {
            "title": "应用线程并发改引用：漏标两条件凑齐",
            "sub": "就在 B 扫完之前，应用插了一刀、删了一刀",
            "dur": 3.6,
            "boxes": _graph_boxes("dark", "amber", "gray"),
            "arrows": [
                {"from": "root", "to": "A"}, {"from": "A", "to": "B"},
                {"from": "B", "to": "C", "dashed": True, "color": WARN},
                {"from": "A", "to": "C", "color": WARN, "width": 3,
                 "pts": [(440, 140), (440, 110), (1000, 110), (1000, 140)], "label": "① A.f = C（黑→白 新增）"},
            ],
            "notes": [
                {"x": 805, "y": 245, "text": "② B.f = null", "size": 15, "color": WARN, "bold": True},
                {"x": 80, "y": 380, "text": "① 黑 A 插入对白 C 的新引用（条件一成立）", "size": 18, "color": WARN},
                {"x": 80, "y": 420, "text": "② 灰 B 删除了对白 C 的原有引用（条件二成立）", "size": 18, "color": WARN},
                {"x": 80, "y": 480, "text": "C 从此没有灰色路径可达——标记线程看不见它了。", "size": 18, "bold": True},
            ],
        },
        {
            "title": "不加保护：C 被错杀",
            "sub": "标记结束，白 C 按垃圾回收——但 A.f 还指着它",
            "dur": 3.2,
            "boxes": _graph_boxes("dark", "dark", "red"),
            "arrows": [
                {"from": "root", "to": "A"}, {"from": "A", "to": "B"},
                {"from": "A", "to": "C", "color": WARN, "width": 3,
                 "pts": [(440, 140), (440, 110), (1000, 110), (1000, 140)], "label": "A.f 仍指向 C"},
            ],
            "notes": [
                {"x": 80, "y": 380, "text": "B 扫完变黑；C 始终白 → 判死回收。", "size": 18},
                {"x": 80, "y": 425, "text": "可达性分析承诺「摸不到即垃圾」——此刻 C 明明可达，却被回收。", "size": 18, "color": WARN, "bold": True},
                {"x": 80, "y": 470, "text": "程序拿到悬空引用：漏标是正确性事故，不是性能问题。", "size": 18},
            ],
        },
        {
            "title": "SATB 救场：引用被覆盖前，旧值入队",
            "sub": "Snapshot At The Beginning——按标记开始瞬间的快照判活",
            "dur": 3.4,
            "boxes": _graph_boxes("dark", "dark", "green") + [
                {"id": "q", "x": 430, "y": 420, "w": 360, "h": 130, "style": "green", "title": "SATB 标记队列",
                 "lines": ["写屏障：B.f 被覆盖前", "把旧值 C 压入队列 → C 判活"]},
            ],
            "arrows": [
                {"from": "root", "to": "A"}, {"from": "A", "to": "B"},
                {"from": "A", "to": "C", "pts": [(440, 140), (440, 110), (1000, 110), (1000, 140)]},
                {"from": "B", "to": "q", "color": OK, "dashed": True, "label": "旧值 C"},
            ],
            "notes": [
                {"x": 80, "y": 600, "text": "快照里活、实际已死的对象本轮不回收——浮动垃圾偏多，是 SATB 的代价。", "size": 17},
                {"x": 80, "y": 640, "text": "G1 的并发标记周期（第 6 节）用的就是这套协议。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "两大流派：各破一个条件",
            "sub": "破坏任一条件即可——增量更新与 SATB 正好各选一边",
            "dur": 3.6,
            "boxes": [
                {"id": "iu", "x": 80, "y": 150, "w": 490, "h": 260, "style": "blue", "title": "增量更新 Incremental Update",
                 "lines": ["破条件①：记下黑→白新增引用", "黑对象「染回灰」，重新标记再扫一遍",
                          "代价：重新标记 STW 略长", "使用者：CMS（14 已删除，历史注脚）"]},
                {"id": "satb", "x": 630, "y": 150, "w": 490, "h": 260, "style": "green", "title": "SATB 快照标记",
                 "lines": ["破条件②：引用删除前旧值入队", "按开始瞬间快照判活", "代价：浮动垃圾偏多",
                          "使用者：G1（25 默认收集器）"]},
            ],
            "notes": [
                {"x": 80, "y": 470, "text": "ZGC / Shenandoah 不走这两条路：读屏障 + 着色指针，读取时自愈转发，", "size": 18},
                {"x": 80, "y": 510, "text": "把重新标记也并发掉——这就是它们停顿与堆大小无关的机制底座。", "size": 18},
                {"x": 80, "y": 570, "text": "写屏障的另一份兼职：维护卡表 / RSet（跨 region 引用的记账本）。", "size": 17, "color": MUTED},
            ],
        },
    ],
    "poster": {
        "title": "G1 的堆布局：一切皆 Region（JDK 25 默认）",
        "sub": "堆 = 约 2048 个等大 Region（-Xmx 自动定大小）；每个 Region 的角色随 GC 动态切换",
        "boxes": [
            {"id": "cset", "x": 680, "y": 140, "w": 460, "h": 130, "style": "blue", "title": "CSet 停顿预测",
             "lines": ["每轮挑「回收收益/耗时比」最高的 region 集合", "目标 MaxGCPauseMillis=200ms（软约束）"]},
            {"id": "ihop", "x": 680, "y": 300, "w": 460, "h": 130, "style": "amber", "title": "IHOP 并发标记",
             "lines": ["整堆占用达 45% 触发 SATB 并发标记", "随后 Mixed GC 顺带清老 region"]},
            {"id": "hum", "x": 680, "y": 460, "w": 460, "h": 130, "style": "purple", "title": "humongous 特殊通道",
             "lines": ["> region 一半的对象直接进 H region", "分配失败即 Full GC（JEP 307 起并行）"]},
        ],
        "notes": [
            {"x": 60, "y": 520, "text": "E=Eden  S=Survivor  O=Old  H=Humongous  C=本轮 CSet 选中（红）  空=空闲", "size": 17, "bold": True},
            {"x": 60, "y": 565, "text": "RSet 记录跨 region 引用：G1 并行的本钱，也是内存税（堆的 10~20% 量级）。", "size": 17, "color": MUTED},
        ],
        "draw": None,  # 由下方 _g1_grid 注入
    },
}


def _g1_grid(d, s):
    """左侧 Region 网格：10 列 × 6 行，角色配色与图例一致。"""
    import engine
    pattern = [
        "EEESSSOOOO",
        "EEESSOOOOH",
        "EESSOOOOHH",
        "ESSOCCOOO.",
        "SSOOOCCOO.",
        "SOOOOCCOO.",
    ]
    cmap = {"E": STYLES["blue"], "S": STYLES["green"], "O": STYLES["amber"],
            "H": STYLES["purple"], "C": STYLES["red"], ".": STYLES["gray"]}
    x0, y0, cell, gap = 60, 150, 48, 8
    for r, row in enumerate(pattern):
        for c, ch in enumerate(row):
            st = cmap[ch]
            x, y = (x0 + c * (cell + gap)) * s, (y0 + r * (cell + gap)) * s
            d.rounded_rectangle([x, y, x + cell * s, y + cell * s], radius=6 * s,
                                fill=st["fill"], outline=st["border"], width=max(2, int(2 * s)))
            if ch != ".":
                engine.draw_text(d, x + cell * s / 2, y + cell * s / 2, ch, 18 * s, st["hdr"], True, anchor="mm")


GC_MARKING["poster"]["draw"] = _g1_grid

# ---------------------------------------------------------------------------
# 030 类加载：生命周期与双亲委派（gif）+ 25 加载器版图（poster）
# ---------------------------------------------------------------------------

_LOADERS = [
    {"id": "cd", "x": 60, "y": 150, "w": 240, "h": 100, "style": "amber", "title": "自定义加载器", "center": True},
    {"id": "ap", "x": 360, "y": 150, "w": 240, "h": 100, "style": "green", "title": "App", "center": True},
    {"id": "pl", "x": 660, "y": 150, "w": 240, "h": 100, "style": "blue", "title": "Platform", "center": True},
    {"id": "bo", "x": 960, "y": 150, "w": 180, "h": 100, "style": "dark", "title": "Bootstrap", "center": True},
]

CLASS_LOADING = {
    "gif": [
        {
            "title": "加载：字节流 → 类模板 + Class 对象",
            "sub": "class 文件躺在磁盘只是字节，加载是跨向运行时的门",
            "dur": 3.0,
            "boxes": [
                {"id": "src", "x": 60, "y": 150, "w": 300, "h": 160, "style": "plain", "title": "字节流来源",
                 "lines": ["本地 / jar / 网络", "动态生成 / 加解密还原"]},
                {"id": "tpl", "x": 450, "y": 150, "w": 320, "h": 160, "style": "blue", "title": "方法区：类模板",
                 "lines": ["运行时常量池", "字段 / 方法元数据"]},
                {"id": "cls", "x": 860, "y": 150, "w": 280, "h": 160, "style": "green", "title": "堆：Class 对象",
                 "lines": ["访问模板的 Java 入口"]},
            ],
            "arrows": [{"from": "src", "to": "tpl"}, {"from": "tpl", "to": "cls"}],
            "notes": [
                {"x": 60, "y": 380, "text": "数组类特规：不由类加载器创建，JVM 运行时直接生成；元素类型仍走加载器。", "size": 18},
                {"x": 60, "y": 425, "text": "int[] / String[] 的 getClassLoader() 都是 null（元素无加载器）。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "链接三阶段：顺序不保证是规范留的口子",
            "sub": "验证 / 准备 / 解析——HotSpot 惰性解析",
            "dur": 3.0,
            "boxes": [
                {"id": "v", "x": 60, "y": 150, "w": 340, "h": 170, "style": "blue", "title": "验证",
                 "lines": ["格式 / 语义 / 字节码 / 符号", "非法字节码进不了运行时"]},
                {"id": "p", "x": 430, "y": 150, "w": 340, "h": 170, "style": "amber", "title": "准备",
                 "lines": ["static 类变量赋默认值", "0 / null / false"]},
                {"id": "r", "x": 800, "y": 150, "w": 340, "h": 170, "style": "gray", "title": "解析",
                 "lines": ["符号引用 → 直接引用", "HotSpot 常推迟到初始化后"]},
            ],
            "notes": [
                {"x": 60, "y": 390, "text": "规范只约束阶段语义，不保证验证/准备/解析严格顺序。", "size": 18, "bold": True},
                {"x": 60, "y": 435, "text": "HotSpot 实际：加载-验证-准备-初始化按序；解析用到才做（动态链接的性能动机）。", "size": 18},
            ],
        },
        {
            "title": "准备 vs 初始化：static 变量的两次赋值",
            "sub": "默认值占位在前，<clinit> 真值在后",
            "dur": 3.2,
            "boxes": [
                {"id": "n", "x": 60, "y": 150, "w": 500, "h": 180, "style": "amber", "title": "static int n = 100",
                 "lines": ["准备：n = 0（类型默认值）", "初始化：<clinit> 里 putstatic n = 100"]},
                {"id": "f", "x": 640, "y": 150, "w": 500, "h": 180, "style": "green", "title": "static final int C = 100",
                 "lines": ["编译期常量：ConstantValue 属性承载", "准备阶段直接赋 100，无 <clinit> 参与"]},
            ],
            "notes": [
                {"x": 60, "y": 400, "text": "需运行时算的 static final（new Random().nextInt()）不享受常量待遇，归初始化。", "size": 18},
                {"x": 60, "y": 445, "text": "实例变量不在准备阶段登场——随对象一起进堆。", "size": 18, "color": MUTED},
            ],
        },
        {
            "title": "初始化：<clinit> 与主动/被动判定",
            "sub": "类初始化锁保证多线程下只执行一次",
            "dur": 3.2,
            "boxes": [
                {"id": "cl", "x": 60, "y": 150, "w": 520, "h": 180, "style": "blue", "title": "<clinit>() 类构造器",
                 "lines": ["静态赋值 + 静态块按源码顺序合并", "类初始化锁：其余线程等待取现成结果"]},
                {"id": "ac", "x": 660, "y": 150, "w": 480, "h": 180, "style": "plain", "title": "主动使用（触发初始化）",
                 "lines": ["new / 读写 static / 调 static 方法", "反射 / MethodHandle 首调", "子类初始化连带父类 / VM 主类"]},
            ],
            "notes": [
                {"x": 60, "y": 400, "text": "被动四大金刚（不触发）：子类引父类常量 / new Parent[8] /", "size": 18},
                {"x": 60, "y": 440, "text": "forName(name, false, loader) / loadClass()——实战全部实测。", "size": 18},
            ],
        },
        {
            "title": "卸载：三个「同时」缺一不可",
            "sub": "类结束生命周期的条件",
            "dur": 3.0,
            "boxes": [
                {"id": "i", "x": 60, "y": 150, "w": 340, "h": 140, "style": "gray", "title": "所有实例已回收", "center": True},
                {"id": "l", "x": 430, "y": 150, "w": 340, "h": 140, "style": "gray", "title": "加载器已回收", "center": True},
                {"id": "c", "x": 800, "y": 150, "w": 340, "h": 140, "style": "gray", "title": "Class 对象不可再访问", "center": True},
            ],
            "notes": [
                {"x": 60, "y": 360, "text": "Bootstrap/App 加载的类事实上永不卸载（加载器与 VM 同寿）。", "size": 18},
                {"x": 60, "y": 405, "text": "只有自定义加载器承载的类可卸载：OSGi/JSP 热替换、Flink 作业卸载的设计依据。", "size": 18},
                {"x": 60, "y": 450, "text": "25 观察：-Xlog:class+load=info,class+unload=info。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "双亲委派①：loadClass 先问父，逐级向上",
            "sub": "例：加载 classpath 上的 demo.Hello",
            "dur": 3.0,
            "boxes": _LOADERS,
            "arrows": [
                {"from": "cd", "to": "ap"},
                {"from": "ap", "to": "pl"}, {"from": "pl", "to": "bo"},
            ],
            "notes": [
                {"x": 330, "y": 125, "text": "先问父", "size": 14, "color": MUTED, "anchor": "mm"},
                {"x": 60, "y": 330, "text": "委派逻辑住在 ClassLoader.loadClass 二十行里：缓存 → 问父 → 父不到才 findClass。", "size": 18},
                {"x": 60, "y": 375, "text": "父子是组合（parent 字段）不是继承——「父子是继承」是常见误述。", "size": 18, "color": MUTED},
            ],
        },
        {
            "title": "双亲委派②：父加载不到，回落自己领地",
            "sub": "demo.Hello 不是核心/平台模块 → App.findClass 命中",
            "dur": 3.2,
            "boxes": [dict(b, style="green") if b["id"] == "ap" else b for b in _LOADERS],
            "arrows": [
                {"from": "bo", "to": "pl", "dashed": True, "color": MUTED},
                {"from": "pl", "to": "ap", "dashed": True, "color": MUTED},
            ],
            "notes": [
                {"x": 630, "y": 262, "text": "ClassNotFoundException 回落", "size": 14, "color": MUTED},
                {"x": 60, "y": 330, "text": "findClass 是留给子类的扩展点：自定义逻辑写 findClass，别动 loadClass。", "size": 18, "bold": True},
                {"x": 60, "y": 375, "text": "动了 loadClass 就等于拆掉委派链——「破坏双亲委派」的技术入口。", "size": 18},
            ],
        },
        {
            "title": "SPI 后门：线程上下文类加载器",
            "sub": "父加载器看不见子的类——反向委派合法化",
            "dur": 3.4,
            "boxes": [
                {"id": "dm", "x": 60, "y": 150, "w": 360, "h": 150, "style": "dark", "title": "DriverManager",
                 "lines": ["Bootstrap 加载的 java.sql 核心类"]},
                {"id": "ctx", "x": 480, "y": 150, "w": 320, "h": 150, "style": "amber", "title": "线程上下文加载器",
                 "lines": ["Thread.setContextClassLoader", "main 线程默认 = app"]},
                {"id": "drv", "x": 860, "y": 150, "w": 280, "h": 150, "style": "green", "title": "JDBC 驱动类",
                 "lines": ["用户 classpath", "Bootstrap 看不见"]},
            ],
            "arrows": [{"from": "dm", "to": "ctx"}, {"from": "ctx", "to": "drv"}],
            "notes": [
                {"x": 450, "y": 125, "text": "反向问子", "size": 14, "color": MUTED, "anchor": "mm"},
                {"x": 830, "y": 125, "text": "加载驱动", "size": 14, "color": MUTED, "anchor": "mm"},
                {"x": 60, "y": 370, "text": "JNDI/JDBC/Cipher 同模式；基础章 SPI机制篇有全链路实测。", "size": 18},
                {"x": 60, "y": 415, "text": "底线未动：defineClass 对 java.lang.* 包名直接抛 SecurityException（25 实测）。", "size": 18, "color": WARN},
            ],
        },
        {
            "title": "命名空间：一个类 = 加载器 + 类名",
            "sub": "同名类在不同加载器下是两个类",
            "dur": 3.2,
            "boxes": [
                {"id": "n1", "x": 60, "y": 150, "w": 500, "h": 150, "style": "blue", "title": "加载器 A + demo.Hello",
                 "lines": ["Class 实例 c1"]},
                {"id": "n2", "x": 640, "y": 150, "w": 500, "h": 150, "style": "amber", "title": "加载器 B + demo.Hello",
                 "lines": ["Class 实例 c2"]},
            ],
            "notes": [
                {"x": 60, "y": 370, "text": "c1 == c2 → false；c2.isInstance(o1) → false（实战逐条复现）。", "size": 18, "bold": True},
                {"x": 60, "y": 415, "text": "命名空间 = 自己 + 全部父加载器的类集合；可见性单向：子可见父，反向不行。", "size": 18},
                {"x": 60, "y": 460, "text": "缺了这层隔离，「容器」就无从谈起——Tomcat 多应用各持一份 commons-lang 靠的就是它。", "size": 17, "color": MUTED},
            ],
        },
    ],
    "poster": {
        "title": "JDK 25 加载器版图：三层内置 + 自定义（组合非继承）",
        "sub": "Extension 已随模块系统退役（JEP 261）；内置实现类换为 jdk.internal.loader.ClassLoaders",
        "boxes": [
            {"id": "bo", "x": 80, "y": 120, "w": 420, "h": 100, "style": "dark", "title": "Bootstrap（C++，Java 侧恒 null）",
             "lines": ["java.base 等核心模块"]},
            {"id": "pl", "x": 80, "y": 260, "w": 420, "h": 100, "style": "blue", "title": "Platform（9 取代 Extension）",
             "lines": ["java.net.http / java.sql 等平台模块"]},
            {"id": "ap", "x": 80, "y": 400, "w": 420, "h": 100, "style": "green", "title": "App（不再继承 URLClassLoader）",
             "lines": ["classpath / module-path"]},
            {"id": "cd", "x": 80, "y": 540, "w": 420, "h": 100, "style": "amber", "title": "自定义：重写 findClass",
             "lines": ["extends ClassLoader", "parent 字段指向 App（组合非继承）"]},
            {"id": "cl", "x": 620, "y": 120, "w": 240, "h": 90, "style": "plain", "title": "ClassLoader 实例", "center": True},
            {"id": "co", "x": 920, "y": 120, "w": 220, "h": 90, "style": "blue", "title": "Class 对象（堆）", "center": True},
            {"id": "in", "x": 620, "y": 280, "w": 240, "h": 90, "style": "plain", "title": "实例对象", "center": True},
            {"id": "ma", "x": 920, "y": 280, "w": 220, "h": 90, "style": "gray", "title": "方法区类模板", "center": True},
            {"id": "sy", "x": 620, "y": 440, "w": 520, "h": 60, "style": "gray", "title": "Tomcat System：catalina.jar 启动路径", "center": True},
            {"id": "co2", "x": 620, "y": 520, "w": 520, "h": 60, "style": "blue", "title": "Common：${catalina.home}/lib 全员共享", "center": True},
            {"id": "w1", "x": 620, "y": 600, "w": 520, "h": 70, "style": "amber", "title": "Webapp × N：本地优先（delegate=false）", "center": True},
        ],
        "arrows": [
            {"from": "cd", "to": "ap"}, {"from": "ap", "to": "pl"}, {"from": "pl", "to": "bo"},
            {"from": "cl", "to": "co", "label": "缓存"},
            {"from": "co", "to": "cl", "pts": [(1030, 120), (1030, 95), (740, 95), (740, 120)], "label": "getClassLoader()"},
            {"from": "in", "to": "co", "pts": [(740, 280), (740, 240), (1030, 240), (1030, 210)], "label": "getClass()"},
            {"from": "co", "to": "ma", "dashed": True},
            {"from": "sy", "to": "co2"}, {"from": "co2", "to": "w1"},
        ],
        "notes": [
            {"x": 80, "y": 690, "text": "卸载钥匙：类不卸载、加载器不回收、Class 对象一直可达——三者互为因果（双向引用三角）。", "size": 16, "color": MUTED},
        ],
    },
}

# ---------------------------------------------------------------------------
# 040 内存区域：对象创建五步与访问定位（gif）+ 25 区域地图（poster）
# ---------------------------------------------------------------------------

MEMORY_AREAS = {
    "gif": [
        {
            "title": "对象创建①：类加载检查",
            "sub": "new 指令只是起点：常量池里的类符号引用先过问",
            "dur": 3.0,
            "boxes": [
                {"id": "nw", "x": 60, "y": 150, "w": 260, "h": 120, "style": "blue", "title": "new 指令",
                 "lines": ["常量池类符号引用"]},
                {"id": "chk", "x": 400, "y": 150, "w": 360, "h": 120, "style": "amber", "title": "已加载/链接/初始化？",
                 "lines": ["没有则先触发类加载"]},
                {"id": "ld", "x": 840, "y": 150, "w": 300, "h": 120, "style": "green", "title": "类加载机制",
                 "lines": ["030 篇的主场"]},
            ],
            "arrows": [{"from": "nw", "to": "chk"}, {"from": "chk", "to": "ld", "label": "未加载"}],
            "notes": [
                {"x": 60, "y": 340, "text": "五步的第一步：类没就位，对象无从谈起——加载/链接/初始化任一缺失都先补。", "size": 18},
            ],
        },
        {
            "title": "对象创建②：分配内存的两种划法",
            "sub": "堆规整与否决定算法；并发安全靠 TLAB 或 CAS",
            "dur": 3.2,
            "boxes": [
                {"id": "bump", "x": 60, "y": 150, "w": 360, "h": 150, "style": "blue", "title": "指针碰撞",
                 "lines": ["规整堆：带整理的收集器", "顶指针后移对象大小"]},
                {"id": "free", "x": 460, "y": 150, "w": 360, "h": 150, "style": "amber", "title": "空闲列表",
                 "lines": ["碎片堆：不整理的收集器", "列表里挑足够大的块"]},
                {"id": "tlab", "x": 860, "y": 150, "w": 280, "h": 150, "style": "green", "title": "TLAB",
                 "lines": ["每线程私有缓冲", "碰撞免锁，默认开"]},
            ],
            "notes": [
                {"x": 60, "y": 370, "text": "不用 TLAB 时靠 CAS + 失败重试保证并发分配不互踩。", "size": 18},
                {"x": 60, "y": 415, "text": "大对象与 G1 humongous（>region 一半）走特殊路径，不进普通 Eden 分配。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "对象创建③：零值初始化",
            "sub": "成员变量有默认值的机制出处",
            "dur": 3.0,
            "boxes": [
                {"id": "fields", "x": 60, "y": 150, "w": 520, "h": 160, "style": "blue", "title": "实例字段 = 类型默认值",
                 "lines": ["int→0  引用→null  boolean→false", "分配到的内存先全部抹零"]},
                {"id": "local", "x": 660, "y": 150, "w": 480, "h": 160, "style": "gray", "title": "局部变量不在此列",
                 "lines": ["局部变量表不抹零", "必须显式赋值，否则编译报错"]},
            ],
            "notes": [
                {"x": 60, "y": 380, "text": "零值在构造器之前：所以构造器里读未赋值字段拿到的是 0/null，不是随机值。", "size": 18},
            ],
        },
        {
            "title": "对象创建④：设置对象头",
            "sub": "mark word + klass 指针，对象的身份证与户口本",
            "dur": 3.2,
            "boxes": [
                {"id": "mark", "x": 60, "y": 150, "w": 420, "h": 160, "style": "amber", "title": "mark word",
                 "lines": ["hashCode / GC 分代年龄 / 锁状态", "synchronized 锁膨胀史住在这里"]},
                {"id": "klass", "x": 560, "y": 150, "w": 300, "h": 160, "style": "blue", "title": "klass 指针",
                 "lines": ["指向 Metaspace 的 Klass", "堆 <32GB 压缩成 4B"]},
                {"id": "meta", "x": 920, "y": 150, "w": 220, "h": 160, "style": "gray", "title": "Metaspace", "center": True},
            ],
            "arrows": [{"from": "klass", "to": "meta"}],
            "notes": [
                {"x": 60, "y": 380, "text": "数组头多一个 length 字段（mark+klass+4 = 旧口径 16B）。", "size": 18},
                {"x": 60, "y": 425, "text": "JEP 519 紧凑头把 12B 压到 8B：25 默认仍关（实测 flag=false）。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "对象创建⑤：<init> 与半初始化窗口",
            "sub": "构造器跑完对象才可用；2~4 与 5 之间是重排序事故窗口",
            "dur": 3.4,
            "boxes": [
                {"id": "half", "x": 60, "y": 150, "w": 500, "h": 170, "style": "red", "title": "半初始化窗口",
                 "lines": ["②~④ 已完成、构造器未执行", "别的线程看到它 = 重排序事故"]},
                {"id": "init", "x": 640, "y": 150, "w": 500, "h": 170, "style": "green", "title": "<init> 构造器",
                 "lines": ["invokespecial 按源码赋值", "至此对象才「可用」"]},
            ],
            "arrows": [{"from": "half", "to": "init"}],
            "notes": [
                {"x": 60, "y": 390, "text": "DCL 单例加 volatile 就是堵这个窗口：禁止「分配-构造」重排序对外可见。", "size": 18, "bold": True},
            ],
        },
        {
            "title": "访问定位：句柄还是直接指针",
            "sub": "规范只说 reference 指向对象，怎么找是实现自由",
            "dur": 3.2,
            "boxes": [
                {"id": "ref", "x": 60, "y": 150, "w": 240, "h": 120, "style": "plain", "title": "reference", "center": True},
                {"id": "hd", "x": 400, "y": 120, "w": 360, "h": 120, "style": "gray", "title": "句柄访问",
                 "lines": ["reference→句柄→实例/类", "GC 移动只改句柄"]},
                {"id": "dp", "x": 400, "y": 300, "w": 360, "h": 120, "style": "green", "title": "直接指针（HotSpot）",
                 "lines": ["reference 直存对象地址", "GC 移动须同步更新 reference"]},
                {"id": "obj", "x": 860, "y": 300, "w": 280, "h": 120, "style": "blue", "title": "对象（堆）", "center": True},
            ],
            "arrows": [{"from": "ref", "to": "hd"}, {"from": "ref", "to": "dp"}, {"from": "dp", "to": "obj"}],
            "notes": [
                {"x": 60, "y": 470, "text": "直接指针少一次解引用：访问快；代价是转移/重定位与读屏障要更新引用（060 篇 ZGC）。", "size": 18},
                {"x": 60, "y": 515, "text": "GC 前后对象地址会变：拿地址当对象身份是排障反模式。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "逃逸分析：new 不一定上堆",
            "sub": "C2 内联后判定对象不逃出方法 → 标量替换拆掉堆分配",
            "dur": 3.2,
            "boxes": [
                {"id": "ea", "x": 60, "y": 150, "w": 520, "h": 170, "style": "blue", "title": "逃逸分析（C2）",
                 "lines": ["内联后判定对象不逃出方法", "没被返回 / 没赋字段 / 没进集合"]},
                {"id": "sr", "x": 660, "y": 150, "w": 480, "h": 170, "style": "green", "title": "标量替换",
                 "lines": ["对象拆成局部标量，堆分配消失", "new 计数 ≠ 堆增长是正常现象"]},
            ],
            "arrows": [{"from": "ea", "to": "sr"}],
            "notes": [
                {"x": 60, "y": 390, "text": "失效常见触发：对象进 Object[]、被 volatile 修饰、方法太大没被内联。", "size": 18},
                {"x": 60, "y": 435, "text": "6u23 起默认开（DoEscapeAnalysis/EliminateAllocations），25 延续并增强。", "size": 17, "color": MUTED},
            ],
        },
    ],
    "poster": {
        "title": "HotSpot 25 运行时数据区：规范与实现两层话术",
        "sub": "线程私有三块 + 共享两块 + 直接内存；方法区是规范抽象，Metaspace 是实现",
        "boxes": [
            {"id": "pc", "x": 60, "y": 120, "w": 340, "h": 70, "style": "plain", "title": "程序计数器",
             "lines": ["字节码行号；唯一无 OOM 的区域"]},
            {"id": "vs", "x": 60, "y": 210, "w": 340, "h": 150, "style": "blue", "title": "虚拟机栈（-Xss）",
             "lines": ["局部变量表：slot 复用影响 GC", "操作数栈：max_stack 编译期定", "动态链接：→ 运行时常量池", "返回地址：正常/异常退出"]},
            {"id": "nm", "x": 60, "y": 380, "w": 340, "h": 70, "style": "plain", "title": "本地方法栈",
             "lines": ["native 方法调用栈"]},
            {"id": "heap", "x": 440, "y": 120, "w": 340, "h": 150, "style": "amber", "title": "堆（-Xms/-Xmx）",
             "lines": ["G1 Eden / Survivor / Old region", "对象实例 + 数组，GC 主战场", "字符串常量池 7 起住这里"]},
            {"id": "meta", "x": 440, "y": 300, "w": 340, "h": 110, "style": "blue", "title": "Metaspace（本地内存）",
             "lines": ["类元数据 Klass / 方法字节码", "运行时常量池类加载后入此"]},
            {"id": "ccs", "x": 440, "y": 430, "w": 340, "h": 70, "style": "purple", "title": "Compressed Class Space",
             "lines": ["类指针压缩区（默认 1G）"]},
            {"id": "dm", "x": 820, "y": 120, "w": 320, "h": 110, "style": "gray", "title": "直接内存",
             "lines": ["NIO DirectByteBuffer", "不受堆参数约束；OOM 看物理/上限"]},
            {"id": "oh", "x": 820, "y": 260, "w": 320, "h": 150, "style": "green", "title": "对象头账本（第 3 节）",
             "lines": ["mark 8B + klass 4B(压缩) = 12B", "字段 + 8 字节对齐：Object=16B", "JEP 519 紧凑头 8B：25 默认关"]},
        ],
        "arrows": [{"from": "oh", "to": "meta"}],
        "notes": [
            {"x": 60, "y": 560, "text": "溢出指纹：栈深 StackOverflowError / 线程数 unable to create new native thread；堆 Java heap space。", "size": 17},
            {"x": 60, "y": 600, "text": "Metaspace OOM = 类生成器 / ClassLoader 泄漏；Direct buffer memory = 直接内存上限。", "size": 17},
            {"x": 60, "y": 640, "text": "对象不一定在堆上：逃逸分析 + 标量替换让「new 即堆分配」成为过路口径。", "size": 17, "color": MUTED},
        ],
    },
}

# ---------------------------------------------------------------------------
# 050 执行引擎：分层编译与 OSR（gif）+ 双轨全景（poster）
# ---------------------------------------------------------------------------

EXEC_ENGINE = {
    "gif": [
        {
            "title": "双轨制：解释器管启动，JIT 管峰值",
            "sub": "字节码进引擎后分两条路：立刻跑 vs 排队编",
            "dur": 3.2,
            "boxes": [
                {"id": "bc", "x": 60, "y": 150, "w": 240, "h": 120, "style": "plain", "title": "字节码", "center": True},
                {"id": "int", "x": 400, "y": 120, "w": 360, "h": 120, "style": "blue", "title": "解释器 tier 0",
                 "lines": ["启动即执行 + 累加热度", "去优化的着陆垫"]},
                {"id": "q", "x": 400, "y": 300, "w": 360, "h": 120, "style": "amber", "title": "编译请求队列",
                 "lines": ["计数器过阈值才提交", "后台编译线程（实测 12 条）"]},
            ],
            "arrows": [
                {"from": "bc", "to": "int"},
                {"from": "bc", "to": "q", "pts": [(300, 240), (350, 240), (350, 360), (400, 360)]},
            ],
            "notes": [
                {"x": 60, "y": 470, "text": "三态开关：-Xint 纯解释 / -Xmixed 默认混合 / -Xcomp 强制全编。", "size": 18},
                {"x": 60, "y": 515, "text": "实测 908 / 33 / 35 ms：解释与编译差 27 倍，全编反而略亏。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "分层编译：tier 0 → 4 的晋升链",
            "sub": "25 默认 TieredStopAtLevel=4 全开",
            "dur": 3.2,
            "boxes": [
                {"id": "t0", "x": 60, "y": 150, "w": 200, "h": 110, "style": "blue", "title": "tier 0", "center": True, "lines": ["解释执行"]},
                {"id": "t1", "x": 320, "y": 150, "w": 200, "h": 110, "style": "green", "title": "tier 1/2", "center": True, "lines": ["C1 简单编译"]},
                {"id": "t3", "x": 580, "y": 150, "w": 220, "h": 110, "style": "green", "title": "tier 3", "center": True, "lines": ["C1 + profile"]},
                {"id": "t4", "x": 860, "y": 150, "w": 280, "h": 110, "style": "amber", "title": "tier 4", "center": True, "lines": ["C2 全优化"]},
            ],
            "arrows": [{"from": "t0", "to": "t1"}, {"from": "t1", "to": "t3"}, {"from": "t3", "to": "t4"}],
            "notes": [
                {"x": 60, "y": 330, "text": "C1 快而保守先顶上，profile 齐备后 C2 接力全优化——协作而非二选一。", "size": 18},
                {"x": 60, "y": 375, "text": "TieredStopAtLevel=1 只留 C1（短命进程）；0 纯解释做对照实验。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "OSR：循环在半路换轨",
            "sub": "回边计数器触发：不等方法返回，正在跑的栈帧直接换代码",
            "dur": 3.4,
            "boxes": [
                {"id": "frame", "x": 60, "y": 150, "w": 420, "h": 170, "style": "blue", "title": "执行中的栈帧",
                 "lines": ["for 循环：i、sum 在局部变量表", "PC 指向循环中部，不是方法入口"]},
                {"id": "osc", "x": 560, "y": 150, "w": 300, "h": 170, "style": "amber", "title": "C2 OSR 编译",
                 "lines": ["以「循环入口状态」编译", "locals 从栈帧拷入新帧"]},
                {"id": "run", "x": 920, "y": 150, "w": 220, "h": 170, "style": "green", "title": "后续迭代",
                 "lines": ["跑机器码", "日志：% @ 4"]},
            ],
            "arrows": [{"from": "frame", "to": "osc"}, {"from": "osc", "to": "run"}],
            "notes": [
                {"x": 60, "y": 390, "text": "方法级编译抓「高调用」，OSR 抓「长循环」——双轨才不漏热点。", "size": 18},
                {"x": 60, "y": 435, "text": "PrintCompilation 里 % 标记 = OSR；@ 4 是回边目标偏移。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "去优化：假设破产回解释器",
            "sub": "uncommon trap 不是异常，是正常机制",
            "dur": 3.2,
            "boxes": [
                {"id": "c2", "x": 60, "y": 150, "w": 420, "h": 160, "style": "amber", "title": "C2 激进优化",
                 "lines": ["基于类型/分支假设优化", "内联 / 去虚化 / 逃逸分析"]},
                {"id": "trap", "x": 560, "y": 150, "w": 300, "h": 160, "style": "red", "title": "uncommon trap",
                 "lines": ["假设破产", "made not entrant"]},
                {"id": "int", "x": 920, "y": 150, "w": 220, "h": 160, "style": "blue", "title": "解释器", "center": True},
            ],
            "arrows": [{"from": "c2", "to": "trap"}, {"from": "trap", "to": "int"}],
            "notes": [
                {"x": 60, "y": 380, "text": "回解释重新收集 profile，再编译——解释器是激进优化的兜底着陆点。", "size": 18},
            ],
        },
        {
            "title": "代码缓存：编译产物的房子",
            "sub": "编满了 JIT 停摆退化纯解释——「越跑越慢」经典元凶",
            "dur": 3.2,
            "boxes": [
                {"id": "cc", "x": 60, "y": 150, "w": 520, "h": 170, "style": "blue", "title": "Code Cache（默认 240MB）",
                 "lines": ["分段：profiled / non-profiled / non-nmethods", "满了 JIT 停摆 → 纯解释"]},
                {"id": "aot", "x": 660, "y": 150, "w": 480, "h": 170, "style": "green", "title": "AOT cache（另一块只读映射）",
                 "lines": ["不与 code cache 抢预算", "Leyden 预热存档"]},
            ],
            "notes": [
                {"x": 60, "y": 390, "text": "观察：-Xlog:codecache+age；BackgroundCompilation=true 后台编译不阻塞执行线程。", "size": 18},
            ],
        },
        {
            "title": "Leyden AOT：record → create → run",
            "sub": "把第一次运行的 JIT 成果存档，第二次直接续档",
            "dur": 3.4,
            "boxes": [
                {"id": "rec", "x": 60, "y": 150, "w": 340, "h": 150, "style": "blue", "title": "① record",
                 "lines": ["正常跑一遍", "编译配方记入 conf"]},
                {"id": "cre", "x": 460, "y": 150, "w": 340, "h": 150, "style": "amber", "title": "② create",
                 "lines": ["离线预生成 nmethod", "AOTCacheOutput"]},
                {"id": "run", "x": 860, "y": 150, "w": 280, "h": 150, "style": "green", "title": "③ run",
                 "lines": ["-XX:AOTCache 挂载", "跳过预热段"]},
            ],
            "arrows": [{"from": "rec", "to": "cre"}, {"from": "cre", "to": "run"}],
            "notes": [
                {"x": 60, "y": 370, "text": "JEP 483@24 实验 → JEP 514@25 转 product；实测 116ms → 98ms，省的是启动/预热段。", "size": 18},
                {"x": 60, "y": 415, "text": "它是 JIT 缓存不是 native-image：去优化与继续分层编译照常工作。", "size": 17, "color": MUTED},
            ],
        },
    ],
    "poster": {
        "title": "执行引擎全景：两条热轨道 + 一条冷旁路",
        "sub": "解释器兜启动与去优化，C1/C2 接力峰值，Leyden AOT 把预热提前到上一次运行",
        "boxes": [
            {"id": "src", "x": 60, "y": 120, "w": 240, "h": 80, "style": "plain", "title": "Java 源码", "center": True},
            {"id": "bc", "x": 60, "y": 240, "w": 240, "h": 80, "style": "blue", "title": "字节码 class", "center": True},
            {"id": "int", "x": 400, "y": 120, "w": 340, "h": 110, "style": "blue", "title": "解释器 tier 0",
             "lines": ["模板解释器：启动即执行", "profile 采集 + 去优化着陆垫"]},
            {"id": "q", "x": 400, "y": 270, "w": 340, "h": 100, "style": "amber", "title": "编译请求队列",
             "lines": ["调用/回边计数器过阈值", "后台编译线程（实测 12 条）"]},
            {"id": "c1", "x": 400, "y": 410, "w": 340, "h": 100, "style": "green", "title": "C1 tier 1–3",
             "lines": ["编译快、优化保守", "tier 3 带 profile"]},
            {"id": "c2", "x": 820, "y": 410, "w": 320, "h": 100, "style": "amber", "title": "C2 tier 4",
             "lines": ["编译慢、优化激进", "内联 / 逃逸分析 / 去虚化"]},
            {"id": "cc", "x": 820, "y": 120, "w": 320, "h": 110, "style": "gray", "title": "Code Cache 240MB",
             "lines": ["C1/C2 产物分段驻留", "满了 JIT 停摆 → 纯解释"]},
            {"id": "aot", "x": 820, "y": 270, "w": 320, "h": 100, "style": "green", "title": "Leyden AOT cache",
             "lines": ["record→create→run 三步", "只读映射，不抢预算"]},
        ],
        "arrows": [
            {"from": "src", "to": "bc", "label": "javac"},
            {"from": "bc", "to": "int", "pts": [(300, 260), (350, 260), (350, 175), (400, 175)]},
            {"from": "bc", "to": "q"},
            {"from": "int", "to": "q"}, {"from": "q", "to": "c1"},
            {"from": "c1", "to": "c2", "label": "热点升级"},
            {"from": "c2", "to": "int", "dashed": True, "color": WARN,
             "pts": [(1140, 460), (1170, 460), (1170, 95), (570, 95), (570, 120)], "label": "uncommon trap 回退"},
            {"from": "aot", "to": "c2", "dashed": True, "color": OK, "label": "启动挂载"},
        ],
        "notes": [
            {"x": 60, "y": 560, "text": "三态实测：-Xint 908ms / -Xmixed 33ms / -Xcomp 35ms——全编不是更快模式。", "size": 17},
            {"x": 60, "y": 600, "text": "OSR：回边计数器半路换轨，日志特征 % 与 @偏移；去优化是正常机制不是异常。", "size": 17},
            {"x": 60, "y": 640, "text": "TieredStopAtLevel：4 默认全开 / 1 只留 C1 短命进程 / 0 纯解释对照。", "size": 17, "color": MUTED},
        ],
    },
}

# ---------------------------------------------------------------------------
# 020 字节码：操作数栈搬运（gif）+ class 十段与常量池汇合（poster）
# ---------------------------------------------------------------------------

def _os_draw(values):
    """操作数栈单元格：自底向上叠放，values 为底→顶。"""
    def draw(d, s):
        import engine
        x, y0, cw, ch, gap = 740, 440, 220, 60, 8
        for i, v in enumerate(values):
            y = y0 - ch - i * (ch + gap)
            st = STYLES["blue"]
            d.rounded_rectangle([x * s, y * s, (x + cw) * s, (y + ch) * s], radius=8 * s,
                                fill=st["fill"], outline=st["border"], width=max(2, int(2 * s)))
            engine.draw_text(d, (x + cw / 2) * s, (y + ch / 2) * s, str(v), 20 * s, st["hdr"], True, anchor="mm")
    return draw


def _lv(slot3="?"):
    lines = ["slot0 = this", "slot1 = a = 1", "slot2 = b = 2", "slot3 = c = " + slot3]
    return {"id": "lv", "x": 60, "y": 150, "w": 420, "h": 220, "style": "green", "title": "局部变量表", "lines": lines}


_OS_BOX = {"id": "os", "x": 700, "y": 150, "w": 300, "h": 320, "style": "plain", "title": "操作数栈"}

BYTECODE = {
    "gif": [
        {
            "title": "栈模型初始态：数据在局部变量表",
            "sub": "例：int c = a + b;（a=1、b=2 已落 slot）",
            "dur": 2.8,
            "boxes": [_lv(), _OS_BOX],
            "draw": _os_draw([]),
            "notes": [
                {"x": 60, "y": 520, "text": "max_stack=2 编译期定死（Code 属性）；操作数栈此刻为空。", "size": 18},
                {"x": 60, "y": 565, "text": "JVM 面向栈而非寄存器：多数指令只有操作码，数据隐式来自栈顶。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "iload_1：slot1 压栈",
            "sub": "_n 把 slot 编号藏进操作码，省一个字节",
            "dur": 2.6,
            "boxes": [_lv(), _OS_BOX],
            "arrows": [{"from": "lv", "to": "os", "label": "iload_1"}],
            "draw": _os_draw([1]),
            "notes": [
                {"x": 60, "y": 520, "text": "加载指令首字母标类型：i/l/f/d/a；iload_1 = 把 int 型 slot1 压入栈顶。", "size": 18},
            ],
        },
        {
            "title": "iload_2：栈凑齐两个操作数",
            "sub": "iadd 不带操作数：它要的两个 int 就在栈顶",
            "dur": 2.6,
            "boxes": [_lv(), _OS_BOX],
            "arrows": [{"from": "lv", "to": "os", "label": "iload_2"}],
            "draw": _os_draw([1, 2]),
            "notes": [
                {"x": 60, "y": 520, "text": "栈顶 2、次顶 1：max_stack=2 在此刻用到满额。", "size": 18},
            ],
        },
        {
            "title": "iadd：弹二压一",
            "sub": "算术指令的工作区就是操作数栈",
            "dur": 2.8,
            "boxes": [_lv(), _OS_BOX],
            "draw": _os_draw([3]),
            "notes": [
                {"x": 60, "y": 520, "text": "弹出 1、2，压入和 3——没有显式操作数，读懂字节码就是读懂这趟搬运。", "size": 18},
                {"x": 60, "y": 565, "text": "boolean/byte/short/char 无专属算术指令：一律用 int 指令算。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "istore_3：弹栈落位",
            "sub": "搬运闭环：局部变量表 ↔ 操作数栈",
            "dur": 2.8,
            "boxes": [_lv("3"), _OS_BOX],
            "arrows": [{"from": "os", "to": "lv", "label": "istore_3"}],
            "draw": _os_draw([]),
            "notes": [
                {"x": 60, "y": 520, "text": "c=3 落 slot3，栈清空；若后面是 return c，再来一趟 iload_3 + ireturn。", "size": 18},
            ],
        },
        {
            "title": "自增的两副面孔：iinc vs 四条指令",
            "sub": "局部变量单指令；字段读-改-写分离 = 非原子",
            "dur": 3.4,
            "boxes": [
                {"id": "iinc", "x": 60, "y": 150, "w": 520, "h": 170, "style": "green", "title": "i += 2 → iinc 1, 2",
                 "lines": ["单条指令直接对 slot 加", "不经过操作数栈"]},
                {"id": "num", "x": 660, "y": 150, "w": 480, "h": 170, "style": "red", "title": "num++ → 四条指令",
                 "lines": ["getstatic→iconst_1→iadd→putstatic", "读-改-写分离 = 非原子"]},
            ],
            "notes": [
                {"x": 60, "y": 390, "text": "并发章伏笔：字段自增中间可被其他线程插入，要原子性就上锁或原子类。", "size": 18},
            ],
        },
        {
            "title": "字符串拼接：一条 invokedynamic",
            "sub": "JEP 280（9 起）：StringBuilder 链退役",
            "dur": 3.4,
            "boxes": [
                {"id": "src", "x": 60, "y": 150, "w": 300, "h": 150, "style": "plain", "title": "s + i",
                 "lines": ["含变量的拼接"]},
                {"id": "id", "x": 420, "y": 150, "w": 360, "h": 150, "style": "amber", "title": "invokedynamic #21",
                 "lines": ["makeConcatWithConstants", "一条顶替 StringBuilder 链"]},
                {"id": "bsm", "x": 840, "y": 150, "w": 300, "h": 150, "style": "green", "title": "BootstrapMethods",
                 "lines": ["StringConcatFactory", "运行期决定拼接策略"]},
            ],
            "arrows": [{"from": "src", "to": "id"}, {"from": "id", "to": "bsm"}],
            "notes": [
                {"x": 60, "y": 370, "text": "编译期常量 \"ab\"+\"c\" 仍折叠成 ldc \"abc\"；Lambda 与拼接共用 invokedynamic 入口。", "size": 18},
                {"x": 60, "y": 415, "text": "字节码形态 ≠ 运行时行为：引导方法让 JVM 可对热点拼接内联特化。", "size": 17, "color": MUTED},
            ],
        },
    ],
    "poster": {
        "title": "class 文件：一张顺序读取的自描述表",
        "sub": "u1/u2/u4 无符号数 + 表 + 集合；任何一段错位后面全错，魔数校验放最前",
        "boxes": [
            {"id": "h1", "x": 60, "y": 120, "w": 420, "h": 70, "style": "blue", "title": "魔数 + 版本号",
             "lines": ["CAFEBABE + minor/major（25=69）"]},
            {"id": "h2", "x": 60, "y": 210, "w": 420, "h": 90, "style": "amber", "title": "常量池计数器 + 常量池",
             "lines": ["计数=项数+1；变长 cp_info"]},
            {"id": "h3", "x": 60, "y": 320, "w": 420, "h": 90, "style": "plain", "title": "访问标志 + 类/父类 + 接口",
             "lines": ["u2 位掩码；索引全指常量池"]},
            {"id": "h4", "x": 60, "y": 430, "w": 420, "h": 70, "style": "green", "title": "字段表集合",
             "lines": ["不含继承；可能含合成字段"]},
            {"id": "h5", "x": 60, "y": 520, "w": 420, "h": 70, "style": "green", "title": "方法表集合",
             "lines": ["方法体在各自 Code 属性里"]},
            {"id": "h6", "x": 60, "y": 610, "w": 420, "h": 70, "style": "gray", "title": "属性表集合",
             "lines": ["SourceFile / InnerClasses / NestMembers…"]},
            {"id": "cp", "x": 620, "y": 120, "w": 520, "h": 150, "style": "amber", "title": "常量池：一切索引的汇合点",
             "lines": ["17 种 tag：字面量 + 符号引用", "Long/Double 占两槽；计数器从 1 起", "String→Utf8：没有字符数组，一切皆索引"]},
            {"id": "code", "x": 620, "y": 300, "w": 520, "h": 150, "style": "blue", "title": "Code 属性：方法体本体",
             "lines": ["max_stack / max_locals / 字节码序列", "LineNumberTable 默认；LocalVariableTable 要 -g", "StackMapTable：6 起类型校验证据"]},
            {"id": "idyn", "x": 620, "y": 480, "w": 520, "h": 120, "style": "purple", "title": "invokedynamic + BootstrapMethods",
             "lines": ["Lambda / 9+ 字符串拼接共用这一条", "引导方法运行期决定 CallSite"]},
        ],
        "arrows": [
            {"from": "h1", "to": "h2"}, {"from": "h2", "to": "h3"}, {"from": "h3", "to": "h4"},
            {"from": "h4", "to": "h5"}, {"from": "h5", "to": "h6"},
            {"from": "h3", "to": "cp", "pts": [(480, 365), (520, 365), (520, 160), (620, 160)]},
            {"from": "h4", "to": "cp", "pts": [(480, 465), (550, 465), (550, 200), (620, 200)]},
            {"from": "h5", "to": "cp", "pts": [(480, 555), (580, 555), (580, 240), (620, 240)]},
        ],
        "notes": [
            {"x": 620, "y": 630, "text": "字段/方法表的名称与描述符全是常量池下标；解析阶段才换直接引用。", "size": 16},
            {"x": 620, "y": 665, "text": "主版本 = 45 + JDK 大版本：25 → 69；高兼容低、低不兼容高。", "size": 16, "color": MUTED},
        ],
    },
}

# ---------------------------------------------------------------------------
# 010 走进Java：WORA 与四层契约（gif）+ 技术体系海报（poster）
# ---------------------------------------------------------------------------

JAVA_PLATFORM = {
    "gif": [
        {
            "title": "WORA：一次编译、到处运行",
            "sub": "承诺由字节码格式 + JVMS 两个契约兑现，不靠任何一家编译器",
            "dur": 3.2,
            "boxes": [
                {"id": "src", "x": 60, "y": 150, "w": 220, "h": 120, "style": "plain", "title": "Java 源码", "center": True},
                {"id": "bc", "x": 340, "y": 150, "w": 260, "h": 120, "style": "blue", "title": "class 字节码",
                 "lines": ["与平台无关的契约"]},
                {"id": "vm", "x": 660, "y": 150, "w": 240, "h": 120, "style": "amber", "title": "各平台 JVM",
                 "lines": ["HotSpot/OpenJ9/ART"]},
                {"id": "hw", "x": 960, "y": 150, "w": 180, "h": 120, "style": "green", "title": "本机机器码", "center": True},
            ],
            "arrows": [
                {"from": "src", "to": "bc", "label": "javac"},
                {"from": "bc", "to": "vm"}, {"from": "vm", "to": "hw"},
            ],
            "notes": [
                {"x": 60, "y": 340, "text": "javac 产出与平台无关的指令序列；各平台 JVM 负责翻译成本机动作（解释/JIT）。", "size": 18},
                {"x": 60, "y": 385, "text": "x86-64 / aarch64 / riscv64 的差异被 JVM 实现层吃掉，源码与 class 不动。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "跨语言：class 是汇合点",
            "sub": "Kotlin/Scala 不过是换了能产出合法 class 的前端",
            "dur": 3.0,
            "boxes": [
                {"id": "kt", "x": 60, "y": 120, "w": 300, "h": 100, "style": "plain", "title": "Kotlin/Scala/Groovy",
                 "lines": ["换前端编译器"]},
                {"id": "jc", "x": 60, "y": 300, "w": 300, "h": 100, "style": "plain", "title": "javac",
                 "lines": ["Java 前端"]},
                {"id": "bc", "x": 480, "y": 210, "w": 300, "h": 120, "style": "blue", "title": "合法 class 文件", "center": True},
                {"id": "vm", "x": 860, "y": 210, "w": 280, "h": 120, "style": "amber", "title": "任何 JVMS 实现", "center": True},
            ],
            "arrows": [{"from": "kt", "to": "bc"}, {"from": "jc", "to": "bc"}, {"from": "bc", "to": "vm"}],
            "notes": [
                {"x": 60, "y": 470, "text": "统一而强大的 class 格式，是 JVM 成为「跨语言平台」的基石。", "size": 18},
            ],
        },
        {
            "title": "四层契约：各司其职",
            "sub": "语言创新、类格式修订、VM 最小配合——三方协商",
            "dur": 3.4,
            "boxes": [
                {"id": "jls", "x": 60, "y": 120, "w": 520, "h": 130, "style": "blue", "title": "JLS 语言契约",
                 "lines": ["语法与类型系统", "泛型擦除 = 兼容存量字节码的妥协"]},
                {"id": "cf", "x": 660, "y": 120, "w": 480, "h": 130, "style": "amber", "title": "class 文件格式（JVMS Ch.4）",
                 "lines": ["字节码与元数据的二进制布局", "ASM / Class-File API 读写它"]},
                {"id": "jvms", "x": 60, "y": 300, "w": 520, "h": 130, "style": "green", "title": "JVMS 执行契约",
                 "lines": ["指令语义 / 验证 / 链接 / 初始化时序", "规范给约束，实现各有取舍"]},
                {"id": "jdk", "x": 660, "y": 300, "w": 480, "h": 130, "style": "gray", "title": "JDK 交付（JSR 383/400）",
                 "lines": ["平台 API + HotSpot 参考实现", "JRE 发行物名 9 起退役"]},
            ],
            "arrows": [
                {"from": "jls", "to": "cf", "label": "javac"},
                {"from": "cf", "to": "jvms"},
                {"from": "jvms", "to": "jdk", "label": "参考实现"},
            ],
            "notes": [
                {"x": 60, "y": 490, "text": "「泛型为什么运行时没了」的答案在体系分层，不在语法。", "size": 18},
            ],
        },
        {
            "title": "版本节奏：9 是转折点",
            "sub": "弃 1.x 前缀 + 6 个月一刀 + LTS 每 2 年",
            "dur": 3.2,
            "boxes": [
                {"id": "old", "x": 60, "y": 150, "w": 340, "h": 150, "style": "gray", "title": "1.0–8 时代",
                 "lines": ["Java 8 = JDK 1.8", "2~3 年一版"]},
                {"id": "new", "x": 460, "y": 150, "w": 340, "h": 150, "style": "blue", "title": "9 起（2017）",
                 "lines": ["弃 1.x 前缀", "6 个月一版"]},
                {"id": "lts", "x": 860, "y": 150, "w": 280, "h": 150, "style": "green", "title": "LTS 每 2 年",
                 "lines": ["11/17/21/25", "下站 29"]},
            ],
            "arrows": [{"from": "old", "to": "new"}, {"from": "new", "to": "lts"}],
            "notes": [
                {"x": 60, "y": 370, "text": "class 主版本同步跳变：8=52 → 9=53；25=69（45+大版本）。", "size": 18},
                {"x": 60, "y": 415, "text": "LTS 免费安全更新窗口是商业口径，与规范版本无关。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "虚拟机家族：HotSpot 是讨论默认",
            "sub": "普通后端服务无需纠结：Oracle JDK/Temurin 都是 HotSpot",
            "dur": 3.4,
            "boxes": [
                {"id": "hs", "x": 60, "y": 120, "w": 340, "h": 140, "style": "blue", "title": "HotSpot",
                 "lines": ["OpenJDK 主线参考实现", "C1/C2 JIT 成熟度最高"]},
                {"id": "o9", "x": 460, "y": 120, "w": 340, "h": 140, "style": "green", "title": "OpenJ9",
                 "lines": ["IBM J9 开源（2017）", "内存敏感容器场景"]},
                {"id": "gr", "x": 860, "y": 120, "w": 280, "h": 140, "style": "amber", "title": "GraalVM",
                 "lines": ["native-image AOT", "Graal JIT 17 起移出 JDK"]},
                {"id": "art", "x": 60, "y": 320, "w": 340, "h": 140, "style": "purple", "title": "ART",
                 "lines": ["Android：DEX 输入", "装机量最大、生态最隔离"]},
                {"id": "hist", "x": 460, "y": 320, "w": 680, "h": 140, "style": "gray", "title": "历史名单：JRockit / Zing / KJC",
                 "lines": ["JRockit 纯 JIT 赌局成为混合架构的反例", "Zing 无停顿预测 GC 分支入云厂商"]},
            ],
            "notes": [
                {"x": 60, "y": 520, "text": "冷启动极限看 GraalVM native-image 与 Leyden AOT（JEP 483/514）；内存极敏感评估 OpenJ9 或紧凑对象头。", "size": 18},
            ],
        },
    ],
    "poster": {
        "title": "Java 技术体系：四份契约兑现 WORA",
        "sub": "字节码是跨语言与跨实现的汇合点；我们讨论的是 HotSpot 对 JVMS 的实现口径",
        "boxes": [
            {"id": "jls", "x": 60, "y": 120, "w": 340, "h": 100, "style": "blue", "title": "JLS 语言契约",
             "lines": ["语法与类型系统", "javac 与各前端遵守"]},
            {"id": "other", "x": 460, "y": 120, "w": 340, "h": 100, "style": "plain", "title": "其他语言前端",
             "lines": ["Kotlin / Scala / Groovy", "换编译器，同一种 class"]},
            {"id": "jdk", "x": 860, "y": 120, "w": 280, "h": 100, "style": "gray", "title": "JDK 交付",
             "lines": ["平台 API + 工具", "JRE 名 9 起退役"]},
            {"id": "bc", "x": 260, "y": 280, "w": 340, "h": 110, "style": "blue", "title": "class 文件：汇合点",
             "lines": ["CAFEBABE + 主版本 69（25）", "跨语言跨实现的二进制契约"]},
            {"id": "ver", "x": 860, "y": 280, "w": 280, "h": 110, "style": "amber", "title": "版本节奏",
             "lines": ["6 个月一版", "LTS：11/17/21/25"]},
            {"id": "jvms", "x": 260, "y": 450, "w": 340, "h": 110, "style": "amber", "title": "JVMS 执行契约",
             "lines": ["指令语义 / 验证 / 链接", "规范给约束，实现取舍"]},
            {"id": "fam", "x": 860, "y": 450, "w": 280, "h": 110, "style": "green", "title": "虚拟机家族",
             "lines": ["HotSpot 默认口径", "OpenJ9/ART/GraalVM"]},
            {"id": "impl", "x": 60, "y": 600, "w": 1080, "h": 70, "style": "gray",
             "title": "实现：HotSpot（主线）/ OpenJ9 / ART —— 同一 JVMS 约束下各有取舍", "center": True},
        ],
        "arrows": [
            {"from": "jls", "to": "bc", "pts": [(230, 220), (230, 250), (360, 250), (360, 280)], "label": "javac"},
            {"from": "other", "to": "bc", "pts": [(630, 220), (630, 250), (500, 250), (500, 280)]},
            {"from": "bc", "to": "jvms", "label": "加载执行"},
            {"from": "jvms", "to": "impl"},
        ],
        "notes": [
            {"x": 60, "y": 690, "text": "WORA 由字节码格式 + JVMS 两个契约兑现；泛型擦除 / invokedynamic 都是三层协商产物。", "size": 16, "color": MUTED},
        ],
    },
}

MONITOR_TOOLS = {
    "gif": [
        {
            "title": "定位：jps 找进程",
            "sub": "第一步永远是拿到 pid——jps -l 列主类全名",
            "dur": 3.0,
            "boxes": [
                {"id": "tgt", "x": 60, "y": 150, "w": 300, "h": 120, "style": "green", "title": "目标 JVM",
                 "lines": ["MonitorDemo pid=10068", "-Xmx128m G1"]},
                {"id": "perf", "x": 460, "y": 150, "w": 320, "h": 120, "style": "plain", "title": "hsperfdata 文件",
                 "lines": ["perf 内存映射数据源", "jstat 也读它"]},
                {"id": "jps", "x": 880, "y": 150, "w": 260, "h": 120, "style": "blue", "title": "jps -l / -v",
                 "lines": ["主类全名 + 参数"]},
            ],
            "arrows": [
                {"from": "tgt", "to": "perf", "label": "写入"},
                {"from": "jps", "to": "perf", "label": "读取"},
            ],
            "notes": [
                {"x": 60, "y": 340, "text": "-XX:-UsePerfData 关掉数据源，jps/jstat 全瞎；容器里只见同 PID namespace。", "size": 18},
                {"x": 60, "y": 385, "text": "远程监控需 jstatd（RMI 代理）；9 起 jps 属 jdk.jcmd 模块。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "量体温：jstat 看趋势",
            "sub": "jstat -gcutil <pid> 1000 N——1 秒间隔连采看趋势",
            "dur": 3.2,
            "boxes": [
                {"id": "cmd", "x": 60, "y": 150, "w": 300, "h": 130, "style": "blue", "title": "jstat -gcutil",
                 "lines": ["E/O/M/CCS 占用 %", "YGC/FGC/CGC 次数"]},
                {"id": "read", "x": 460, "y": 150, "w": 340, "h": 130, "style": "amber", "title": "两个危险信号",
                 "lines": ["O 只升不降 = 泄漏前兆", "FGC 爬升 + YGC 变密"]},
                {"id": "g1", "x": 880, "y": 150, "w": 260, "h": 130, "style": "green", "title": "G1 特征",
                 "lines": ["S0/S1 恒为 「-」", "Region 动态分代"]},
            ],
            "arrows": [{"from": "cmd", "to": "read"}],
            "notes": [
                {"x": 60, "y": 350, "text": "看绝对量用 -gc（KB）；课程 CMS 时代「看 S0/S1 切换」在 25 默认 G1 下失效。", "size": 18},
            ],
        },
        {
            "title": "线程录像：jstack 三连抓",
            "sub": "CPU 高不是抓一次——间隔 5~10s 抓三份取交集",
            "dur": 3.4,
            "boxes": [
                {"id": "t1", "x": 60, "y": 150, "w": 220, "h": 110, "style": "plain", "title": "jstack #1", "center": True},
                {"id": "t2", "x": 330, "y": 150, "w": 220, "h": 110, "style": "plain", "title": "jstack #2", "center": True},
                {"id": "t3", "x": 600, "y": 150, "w": 220, "h": 110, "style": "plain", "title": "jstack #3", "center": True},
                {"id": "hit", "x": 880, "y": 150, "w": 260, "h": 110, "style": "green", "title": "持续 RUNNABLE",
                 "lines": ["= 人肉火焰图"]},
                {"id": "dl", "x": 60, "y": 320, "w": 760, "h": 120, "style": "amber", "title": "死锁自动检出",
                 "lines": ["Found one Java-level deadlock", "waiting to lock ... which is held by ..."]},
            ],
            "arrows": [{"from": "t1", "to": "t2"}, {"from": "t2", "to": "t3"}, {"from": "t3", "to": "hit"}],
            "notes": [
                {"x": 60, "y": 490, "text": "BLOCKED 聚堆 = 锁竞争；WAITING 多是池子空等（正常）；-l 带锁详情。", "size": 18},
            ],
        },
        {
            "title": "堆透视：histo 与 heap_info",
            "sub": "类直方图本身能读故事——先看分布再决定要不要 dump",
            "dur": 3.2,
            "boxes": [
                {"id": "histo", "x": 60, "y": 150, "w": 340, "h": 130, "style": "blue", "title": "jmap -histo[:live]",
                 "lines": ["实例数 + 字节数排行", "live 先触发一次 Full GC"]},
                {"id": "story", "x": 460, "y": 150, "w": 360, "h": 130, "style": "amber", "title": "榜首读故事",
                 "lines": ["FillerElement + [B 霸榜", "= Humongous 巨对象痕迹"]},
                {"id": "info", "x": 880, "y": 150, "w": 260, "h": 130, "style": "green", "title": "jcmd GC.heap_info",
                 "lines": ["替代已删的 -heap"]},
            ],
            "arrows": [{"from": "histo", "to": "story", "label": "解读"}],
            "notes": [
                {"x": 60, "y": 350, "text": "jmap -heap 已移除（11）、jhat 已删（9）；-F 崩溃模式慢且脆，能用 jcmd 就别 -F。", "size": 18},
            ],
        },
        {
            "title": "留证：重操作放最后",
            "sub": "先轻后重——jstat/jstack 秒级无感，dump 会 STW",
            "dur": 3.2,
            "boxes": [
                {"id": "dump", "x": 60, "y": 150, "w": 340, "h": 130, "style": "amber", "title": "jmap -dump",
                 "lines": ["hprof 堆转储", "实测 128MB 堆 42ms"]},
                {"id": "jfrd", "x": 460, "y": 150, "w": 340, "h": 130, "style": "blue", "title": "jcmd JFR.dump",
                 "lines": ["回溯录制窗口", "dump 的是「过去」"]},
                {"id": "auto", "x": 880, "y": 150, "w": 260, "h": 130, "style": "green", "title": "OOM 自动留证",
                 "lines": ["HeapDumpOnOOM", "永远胜过事后抢救"]},
            ],
            "notes": [
                {"x": 60, "y": 350, "text": "生产大堆 dump 按 GB/秒量级预估 STW；低峰期执行，拷走离线分析。", "size": 18},
                {"x": 60, "y": 395, "text": "JFR 常开：-XX:StartFlightRecording=maxsize=512m,maxage=6h。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "离线定案：MAT 与 JMC",
            "sub": "两份文件在手，重启进程也不怕现场丢失",
            "dur": 3.4,
            "boxes": [
                {"id": "hp", "x": 60, "y": 140, "w": 240, "h": 110, "style": "plain", "title": "demo.hprof", "center": True},
                {"id": "jf", "x": 60, "y": 320, "w": 240, "h": 110, "style": "plain", "title": "rec.jfr", "center": True},
                {"id": "mat", "x": 400, "y": 140, "w": 360, "h": 130, "style": "blue", "title": "MAT",
                 "lines": ["支配树 + Retained Heap", "Leak Suspects 报告"]},
                {"id": "jmc", "x": 400, "y": 320, "w": 360, "h": 130, "style": "green", "title": "JMC / jfr CLI",
                 "lines": ["火焰图视图", "ExecutionSample 采样"]},
                {"id": "verdict", "x": 880, "y": 220, "w": 260, "h": 140, "style": "amber", "title": "定案",
                 "lines": ["泄漏：GC Root 引用链", "CPU：热点栈"]},
            ],
            "arrows": [
                {"from": "hp", "to": "mat"},
                {"from": "jf", "to": "jmc"},
                {"from": "mat", "to": "verdict", "pts": [(760, 205), (810, 205), (810, 265), (880, 265)]},
                {"from": "jmc", "to": "verdict", "pts": [(760, 385), (810, 385), (810, 320), (880, 320)]},
            ],
            "notes": [
                {"x": 60, "y": 510, "text": "MAT 建索引分钟级（1GB 堆），-Xmx 加到文件的 1/8~1/4；别在生产在线开 MAT。", "size": 18},
            ],
        },
        {
            "title": "在线手术：Arthas（可选）",
            "sub": "attach 进目标 JVM——不改代码不重启",
            "dur": 3.2,
            "boxes": [
                {"id": "boot", "x": 60, "y": 150, "w": 300, "h": 120, "style": "plain", "title": "arthas-boot",
                 "lines": ["attach 即 agent 级权限", "容器注意安全边界"]},
                {"id": "cmds", "x": 420, "y": 150, "w": 400, "h": 120, "style": "blue", "title": "五大件",
                 "lines": ["dashboard / thread -n 3", "watch / trace / profiler"]},
                {"id": "rules", "x": 880, "y": 150, "w": 260, "h": 120, "style": "amber", "title": "两条纪律",
                 "lines": ["用完 stop（不是 exit）", "watch 慎用 = 全量日志"]},
            ],
            "arrows": [{"from": "boot", "to": "cmds"}, {"from": "cmds", "to": "rules"}],
            "notes": [
                {"x": 60, "y": 340, "text": "JFR = 被动录像，事故复盘靠它；Arthas = 主动手术，临场救火靠它。", "size": 18},
            ],
        },
    ],
    "poster": {
        "title": "JVM 监控工具选型：问题 → 首选 → 备选",
        "sub": "选错工具比不会用更误事；数据源决定工具边界，先轻后重是纪律",
        "boxes": [
            {"id": "q1", "x": 60, "y": 110, "w": 260, "h": 90, "style": "red", "title": "CPU 飙高",
             "lines": ["持续 100% / 烧核"]},
            {"id": "a1", "x": 400, "y": 110, "w": 420, "h": 90, "style": "blue", "title": "jstack 间隔三连抓",
             "lines": ["取交集里持续 RUNNABLE 的栈"]},
            {"id": "b1", "x": 880, "y": 110, "w": 260, "h": 90, "style": "gray", "title": "Arthas thread -n 3",
             "lines": ["直接点名最忙线程"]},
            {"id": "q2", "x": 60, "y": 225, "w": 260, "h": 90, "style": "red", "title": "GC 频繁 / 停顿长",
             "lines": ["回收跟不上分配"]},
            {"id": "a2", "x": 400, "y": 225, "w": 420, "h": 90, "style": "blue", "title": "jstat -gcutil 连采",
             "lines": ["配 -Xlog:gc 统一日志看曲线"]},
            {"id": "b2", "x": 880, "y": 225, "w": 260, "h": 90, "style": "gray", "title": "gceasy / JFR 事件",
             "lines": ["报告与结构化告警"]},
            {"id": "q3", "x": 60, "y": 340, "w": 260, "h": 90, "style": "red", "title": "怀疑内存泄漏",
             "lines": ["Old 只升不降"]},
            {"id": "a3", "x": 400, "y": 340, "w": 420, "h": 90, "style": "blue", "title": "jmap -dump → MAT",
             "lines": ["支配树 + Leak Suspects 报告"]},
            {"id": "b3", "x": 880, "y": 340, "w": 260, "h": 90, "style": "gray", "title": "HeapDumpOnOOM",
             "lines": ["自动留证胜过抢救"]},
            {"id": "q4", "x": 60, "y": 455, "w": 260, "h": 90, "style": "red", "title": "死锁 / 线程卡死",
             "lines": ["BLOCKED 聚堆"]},
            {"id": "a4", "x": 400, "y": 455, "w": 420, "h": 90, "style": "blue", "title": "jstack 单次即可",
             "lines": ["Found one Java-level deadlock"]},
            {"id": "b4", "x": 880, "y": 455, "w": 260, "h": 90, "style": "gray", "title": "JConsole 线程页",
             "lines": ["一键死锁检测"]},
            {"id": "q5", "x": 60, "y": 570, "w": 260, "h": 90, "style": "red", "title": "生产不能停",
             "lines": ["先轻后重是纪律"]},
            {"id": "a5", "x": 400, "y": 570, "w": 420, "h": 90, "style": "green", "title": "JFR 常开（<2% 开销）",
             "lines": ["jcmd JFR.dump 取历史窗口"]},
            {"id": "b5", "x": 880, "y": 570, "w": 260, "h": 90, "style": "gray", "title": "Arthas watch/trace",
             "lines": ["临时，用完 stop"]},
        ],
        "arrows": [
            {"from": "q1", "to": "a1", "label": "首选"}, {"from": "a1", "to": "b1", "label": "备选"},
            {"from": "q2", "to": "a2", "label": "首选"}, {"from": "a2", "to": "b2", "label": "备选"},
            {"from": "q3", "to": "a3", "label": "首选"}, {"from": "a3", "to": "b3", "label": "备选"},
            {"from": "q4", "to": "a4", "label": "首选"}, {"from": "a4", "to": "b4", "label": "备选"},
            {"from": "q5", "to": "a5", "label": "首选"}, {"from": "a5", "to": "b5", "label": "备选"},
        ],
        "notes": [
            {"x": 60, "y": 690, "text": "数据源决定边界：perf 文件喂 jps/jstat；安全点快照喂 jstack/jmap；JFR 环形缓冲录下「过去」。", "size": 16, "color": MUTED},
        ],
    },
}

GC_TUNING = {
    "gif": [
        {
            "title": "开工前：先定优化指标",
            "sub": "调优从业务场景开始；无监控，不调优",
            "dur": 3.2,
            "boxes": [
                {"id": "pause", "x": 60, "y": 150, "w": 340, "h": 130, "style": "blue", "title": "停顿时间",
                 "lines": ["工作线程被 STW 的时长", "交易/接口类在乎"]},
                {"id": "thru", "x": 460, "y": 150, "w": 340, "h": 130, "style": "green", "title": "吞吐量",
                 "lines": ["用户代码时间 ÷ 总时间", "批处理/计算类在乎"]},
                {"id": "foot", "x": 860, "y": 150, "w": 280, "h": 130, "style": "amber", "title": "内存占用",
                 "lines": ["堆+元空间+栈+堆外", "容器部署密度在乎"]},
            ],
            "notes": [
                {"x": 60, "y": 350, "text": "三角权衡，没有全能冠军；每次只动一组参数，复跑验证才算闭环。", "size": 18},
                {"x": 60, "y": 395, "text": "两条起手公式：YGC 频率 = Eden ÷ 分配速率；Xmx ≈ 3~4 × FGC 后老年代存活占用。", "size": 17, "color": MUTED},
            ],
        },
        {
            "title": "五步模板：现象 → 取证",
            "sub": "取证三件套全部来自监控工具篇",
            "dur": 3.4,
            "boxes": [
                {"id": "sym", "x": 60, "y": 220, "w": 260, "h": 120, "style": "red", "title": "现象",
                 "lines": ["OOM / CPU 100%", "告警与卡顿"]},
                {"id": "e1", "x": 420, "y": 110, "w": 360, "h": 90, "style": "blue", "title": "异常堆栈",
                 "lines": ["看 OOM message 分类"]},
                {"id": "e2", "x": 420, "y": 230, "w": 360, "h": 90, "style": "blue", "title": "线程快照",
                 "lines": ["jstack 三连抓"]},
                {"id": "e3", "x": 420, "y": 350, "w": 360, "h": 90, "style": "blue", "title": "堆转储",
                 "lines": ["jmap -dump 或 OOM 自动导出"]},
                {"id": "next", "x": 880, "y": 220, "w": 260, "h": 120, "style": "green", "title": "进入归因",
                 "lines": ["先轻后重", "dump 放最后"]},
            ],
            "arrows": [
                {"from": "sym", "to": "e1", "pts": [(320, 250), (360, 250), (360, 155), (420, 155)]},
                {"from": "sym", "to": "e2", "pts": [(320, 280), (420, 280)]},
                {"from": "sym", "to": "e3", "pts": [(320, 310), (380, 310), (380, 395), (420, 395)]},
                {"from": "e1", "to": "next", "pts": [(780, 155), (830, 155), (830, 250), (880, 250)]},
                {"from": "e2", "to": "next", "pts": [(780, 275), (880, 275)]},
                {"from": "e3", "to": "next", "pts": [(780, 395), (830, 395), (830, 310), (880, 310)]},
            ],
            "notes": [
                {"x": 60, "y": 490, "text": "统一五步模板：现象 → 取证 → 归因 → 参数/代码修复 → 复跑验证。", "size": 18},
            ],
        },
        {
            "title": "归因：先问「泄漏还是不够」",
            "sub": "堆 OOM 的两条分支——MAT 支配树定案",
            "dur": 3.4,
            "boxes": [
                {"id": "oom", "x": 60, "y": 150, "w": 300, "h": 120, "style": "red", "title": "Java heap space",
                 "lines": ["MAT 支配树找保命集"]},
                {"id": "leak", "x": 460, "y": 110, "w": 340, "h": 110, "style": "amber", "title": "泄漏",
                 "lines": ["保命集无界增长", "改代码，不是改参数"]},
                {"id": "small", "x": 460, "y": 280, "w": 340, "h": 110, "style": "green", "title": "堆不够",
                 "lines": ["存活集正常但堆小", "按 3~4 倍存活集扩堆"]},
                {"id": "verify", "x": 880, "y": 190, "w": 260, "h": 140, "style": "blue", "title": "复跑验证",
                 "lines": ["YGC/FGC 节奏", "进 GC 日志核对"]},
            ],
            "arrows": [
                {"from": "oom", "to": "leak", "pts": [(360, 190), (410, 190), (410, 165), (460, 165)]},
                {"from": "oom", "to": "small", "pts": [(360, 230), (410, 230), (410, 335), (460, 335)]},
                {"from": "leak", "to": "verify", "pts": [(800, 165), (840, 165), (840, 235), (880, 235)]},
                {"from": "small", "to": "verify", "pts": [(800, 335), (840, 335), (840, 290), (880, 290)]},
            ],
            "notes": [
                {"x": 60, "y": 450, "text": "实测堆翻倍 YGC 减半、单次暂停变长——调大堆改善频率不是总账（案例一 128m→1024m）。", "size": 18},
            ],
        },
        {
            "title": "归因分支：元空间与线程",
            "sub": "另外两类 OOM 的根治方向",
            "dur": 3.4,
            "boxes": [
                {"id": "meta", "x": 60, "y": 120, "w": 520, "h": 140, "style": "amber", "title": "Metaspace OOM",
                 "lines": ["动态类海量 / loader 泄漏", "MAT 按 ClassLoader 视图分组"]},
                {"id": "metafix", "x": 660, "y": 120, "w": 480, "h": 140, "style": "green", "title": "根治：复用 loader/代理缓存",
                 "lines": ["生产必设 MaxMetaspaceSize", "默认无上限会吃光本地内存"]},
                {"id": "thr", "x": 60, "y": 320, "w": 520, "h": 140, "style": "blue", "title": "unable to create native thread",
                 "lines": ["栈用的是堆外内存", "64 位时代 Xss 不是第一瓶颈"]},
                {"id": "thrfix", "x": 660, "y": 320, "w": 480, "h": 140, "style": "green", "title": "先修线程泄漏 bug",
                 "lines": ["海量并发 → 虚拟线程（21+）", "OS 配额：threads-max / max_map_count"]},
            ],
            "arrows": [{"from": "meta", "to": "metafix"}, {"from": "thr", "to": "thrfix"}],
            "notes": [
                {"x": 60, "y": 510, "text": "GC overhead limit = 堆濒死报告（98% 时间回收不足 2%）；禁用检查只是改写死因。", "size": 18},
            ],
        },
        {
            "title": "修复：按指标选收集器与配比",
            "sub": "没有最好的收集器，只有最合适的组合",
            "dur": 3.4,
            "boxes": [
                {"id": "g1", "x": 60, "y": 120, "w": 340, "h": 130, "style": "blue", "title": "停顿敏感",
                 "lines": ["G1 MaxGCPauseMillis", "或分代 ZGC（25 默认）"]},
                {"id": "par", "x": 460, "y": 120, "w": 340, "h": 130, "style": "green", "title": "吞吐优先",
                 "lines": ["Parallel GC", "极端分配率下实测反超 G1"]},
                {"id": "ser", "x": 860, "y": 120, "w": 280, "h": 130, "style": "amber", "title": "内存敏感",
                 "lines": ["小堆 + 紧凑对象头", "JEP 519（25）"]},
                {"id": "young", "x": 60, "y": 320, "w": 1080, "h": 120, "style": "plain", "center": True,
                 "title": "年代配比：young 小 → YGC 频繁；大 → 暂停长 + 晋升洪水",
                 "lines": ["G1 时代交给 MaxGCPauseMillis 自调 young；盯 To-space exhausted / 晋升失败信号"]},
            ],
            "notes": [
                {"x": 60, "y": 490, "text": "实测吞吐：Serial 10.7M/s、Parallel 11.3M、G1 4.3M、ZGC 5.7M——ZGC 用吞吐换 ~0 停顿。", "size": 18},
            ],
        },
        {
            "title": "验证：压测闭环",
            "sub": "JMeter GUI 编排、CLI 打压、按时长压",
            "dur": 3.4,
            "boxes": [
                {"id": "jm", "x": 60, "y": 150, "w": 300, "h": 120, "style": "blue", "title": "JMeter CLI 打压",
                 "lines": ["-n 非 GUI，-l 落盘明细", "按时长不按循环数"]},
                {"id": "log", "x": 420, "y": 150, "w": 340, "h": 120, "style": "amber", "title": "读三本账",
                 "lines": ["吞吐 summary / 延迟 p99", "错误率必须 0"]},
                {"id": "gc", "x": 820, "y": 150, "w": 320, "h": 120, "style": "green", "title": "GC 日志核对",
                 "lines": ["STW 占比高 → 回堆/配比", "低 → 查代码/锁/下游"]},
            ],
            "arrows": [
                {"from": "jm", "to": "log"}, {"from": "log", "to": "gc"},
                {"from": "gc", "to": "jm", "dashed": True, "color": WARN,
                 "pts": [(980, 270), (980, 330), (210, 330), (210, 270)], "label": "不达标：每次只动一组参数"},
            ],
            "notes": [
                {"x": 60, "y": 390, "text": "规划、观测、修正三步循环——八篇的最终合流；别把非 GC 问题按 GC 治。", "size": 18},
            ],
        },
    ],
    "poster": {
        "title": "OOM 分诊台：message → 归因 → 修复",
        "sub": "OOM 的 message 就是分诊号；所有分支落点都是「归因 → 修复 → 复跑」",
        "boxes": [
            {"id": "q1", "x": 60, "y": 120, "w": 320, "h": 110, "style": "red", "title": "Java heap space",
             "lines": ["堆：泄漏 or 太小"]},
            {"id": "a1", "x": 440, "y": 120, "w": 380, "h": 110, "style": "blue", "title": "MAT 支配树找保命集",
             "lines": ["[B 霸榜 → 无界集合"]},
            {"id": "b1", "x": 880, "y": 120, "w": 260, "h": 110, "style": "green", "title": "改代码 / 扩堆",
             "lines": ["Xmx=3~4×存活集"]},
            {"id": "q2", "x": 60, "y": 260, "w": 320, "h": 110, "style": "red", "title": "Metaspace",
             "lines": ["类元数据区"]},
            {"id": "a2", "x": 440, "y": 260, "w": 380, "h": 110, "style": "blue", "title": "动态类 / loader 泄漏",
             "lines": ["MAT 按 ClassLoader 分组"]},
            {"id": "b2", "x": 880, "y": 260, "w": 260, "h": 110, "style": "green", "title": "复用 loader/缓存",
             "lines": ["显式设上限早死早埋"]},
            {"id": "q3", "x": 60, "y": 400, "w": 320, "h": 110, "style": "red", "title": "GC overhead limit",
             "lines": ["堆濒死报告，非真耗尽"]},
            {"id": "a3", "x": 440, "y": 400, "w": 380, "h": 110, "style": "blue", "title": "98% 时间回收 <2%",
             "lines": ["O 钉死 99% + FGC 连发"]},
            {"id": "b3", "x": 880, "y": 400, "w": 260, "h": 110, "style": "green", "title": "按堆 OOM 处理",
             "lines": ["禁用检查=延后死期"]},
            {"id": "q4", "x": 60, "y": 540, "w": 320, "h": 110, "style": "red", "title": "native 线程超限",
             "lines": ["unable to create native thread"]},
            {"id": "a4", "x": 440, "y": 540, "w": 380, "h": 110, "style": "blue", "title": "先查线程泄漏 bug",
             "lines": ["64 位 Xss 非第一瓶颈"]},
            {"id": "b4", "x": 880, "y": 540, "w": 260, "h": 110, "style": "green", "title": "虚拟线程（21+）",
             "lines": ["OS 配额与池配置"]},
        ],
        "arrows": [
            {"from": "q1", "to": "a1", "label": "归因"}, {"from": "a1", "to": "b1", "label": "修复"},
            {"from": "q2", "to": "a2", "label": "归因"}, {"from": "a2", "to": "b2", "label": "修复"},
            {"from": "q3", "to": "a3", "label": "归因"}, {"from": "a3", "to": "b3", "label": "修复"},
            {"from": "q4", "to": "a4", "label": "归因"}, {"from": "a4", "to": "b4", "label": "修复"},
        ],
        "notes": [
            {"x": 60, "y": 690, "text": "生产基线：Xms=Xmx + -Xlog:gc* 滚动 + HeapDumpOnOOM + ExitOnOOM；取证动作套监控工具篇十分钟流水线。", "size": 16, "color": MUTED},
        ],
    },
}

SPECS = {
    "gc-collectors": GC_MARKING,
    "class-loading": CLASS_LOADING,
    "memory-areas": MEMORY_AREAS,
    "exec-engine": EXEC_ENGINE,
    "bytecode": BYTECODE,
    "java-platform": JAVA_PLATFORM,
    "monitor-tools": MONITOR_TOOLS,
    "gc-tuning": GC_TUNING,
}