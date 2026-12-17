#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""JVM 章配图渲染引擎（GIF 动画 + 静态海报）。

设计纪律（tech-diagram-pipeline）：
- 版面手写坐标（教学版式是设计出来的）；几何只有一个来源：渲染与自检用同一套矩形。
- 连线正交；auto 路由只走框间走廊；显式 pts 用于复杂走线。
- 标注宁缺勿压：标签压框即丢弃。
- 每步渲染后跑几何自检（框重叠/文字溢出/连线穿框/越界）。
- GIF 用 ffmpeg concat + palettegen/paletteuse，帧时长在 concat 列表里声明。

用法：
    python build.py --list
    python build.py --check <slug>      # 只自检不出产物
    python build.py <slug> [...]        # 生成 gif + poster
    python build.py all
"""
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
TMP = os.path.join(os.environ.get("TEMP", "/tmp"), "jvm-diagrams")

W, H = 1200, 720
BG = (255, 255, 255)
INK = (31, 41, 55)
MUTED = (107, 114, 128)
LINE = (71, 85, 105)
ACCENT = (37, 99, 235)
WARN = (220, 38, 38)
OK = (22, 163, 74)
AMBER = (217, 119, 6)

FONT_DIR = r"C:\Windows\Fonts"
_fcache = {}


def font(size, bold=False, mono=False):
    key = (size, bold, mono)
    if key not in _fcache:
        name = ("consola.ttf" if mono else ("msyhbd.ttc" if bold else "msyh.ttc"))
        _fcache[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    return _fcache[key]


def is_cjk(ch):
    o = ord(ch)
    return (0x2E80 <= o <= 0x9FFF) or (0xF900 <= o <= 0xFAFF) or (0xFF00 <= o <= 0xFFEF) or (0x3000 <= o <= 0x303F)


def runs_of(text):
    out = []
    for ch in text:
        k = "cjk" if is_cjk(ch) else "lat"
        if out and out[-1][0] == k:
            out[-1][1] += ch
        else:
            out.append([k, ch])
    return out


def text_w(text, size, bold=False, mono=False):
    total = 0
    for k, s in runs_of(text):
        f = font(size, bold or k == "cjk", mono and k == "lat")
        total += f.getlength(s)
    return total


def draw_text(d, x, y, text, size, fill=INK, bold=False, mono=False, anchor="lt"):
    """混合字体逐段绘制；anchor 支持 lt/lm/mt/mm。返回总宽。"""
    segs = [(k, s, font(size, bold or k == "cjk", mono and k == "lat")) for k, s in runs_of(text)]
    total = sum(f.getlength(s) for _, s, f in segs)
    if anchor[0] == "m":
        x -= total / 2
    if anchor[1] == "m":
        y -= size * 0.5
    cx = x
    for k, s, f in segs:
        d.text((cx, y), s, font=f, fill=fill)
        cx += f.getlength(s)
    return total


STYLES = {
    "plain":  {"fill": (255, 255, 255), "border": (148, 163, 184), "hdr": (71, 85, 105)},
    "blue":   {"fill": (239, 246, 255), "border": (96, 165, 250),  "hdr": (37, 99, 235)},
    "green":  {"fill": (240, 253, 244), "border": (74, 222, 128),  "hdr": (22, 163, 74)},
    "red":    {"fill": (254, 242, 242), "border": (248, 113, 113), "hdr": (220, 38, 38)},
    "amber":  {"fill": (255, 251, 235), "border": (251, 191, 36),  "hdr": (217, 119, 6)},
    "gray":   {"fill": (243, 244, 246), "border": (156, 163, 175), "hdr": (107, 114, 128)},
    "purple": {"fill": (245, 243, 255), "border": (167, 139, 250), "hdr": (124, 58, 237)},
    "dark":   {"fill": (30, 41, 59),    "border": (30, 41, 59),    "hdr": (15, 23, 42)},
}


def box_rect(b):
    return (b["x"], b["y"], b["x"] + b["w"], b["y"] + b["h"])


def draw_box(d, b, s=1):
    st = STYLES[b.get("style", "plain")]
    x, y, w, h = b["x"] * s, b["y"] * s, b["w"] * s, b["h"] * s
    bw = max(2, int(2 * s))
    if b.get("dashed"):
        d.rounded_rectangle([x, y, x + w, y + h], radius=10 * s, fill=st["fill"])
        per = 2 * (w + h)
        n = max(8, int(per / (14 * s)))
        for i in range(n):
            if i % 2 == 0:
                t0, t1 = i / n, (i + 0.6) / n
                p0, p1 = _perim_pt(x, y, w, h, t0), _perim_pt(x, y, w, h, t1)
                d.line([p0, p1], fill=st["border"], width=bw)
    else:
        d.rounded_rectangle([x, y, x + w, y + h], radius=10 * s, fill=st["fill"], outline=st["border"], width=bw)
    title = b.get("title")
    ty = y + 12 * s
    ts = b.get("tsize", 19) * s
    ls = b.get("lsize", 16) * s
    n = len(b.get("lines", []))
    if b.get("center"):
        # 居中块：标题+行整体垂直居中；纯标题框仍精确落在 h/2（与旧版像素一致）
        block = (ts + 10 * s if title and n else (ts if title else 0)) + n * (ls + 7 * s)
        ty = y + (h - block) / 2
        if title:
            draw_text(d, x + w / 2, ty + ts / 2, title, ts,
                      st["hdr"] if b.get("style") != "dark" else (255, 255, 255), True, anchor="mm")
            ty += ts + 10 * s if n else 0
    elif title:
        draw_text(d, x + 14 * s, ty, title, ts, st["hdr"] if b.get("style") != "dark" else (255, 255, 255), True)
        ty += ts + 10 * s
    for i, ln in enumerate(b.get("lines", [])):
        col = b.get("lcolor", INK if b.get("style") != "dark" else (226, 232, 240))
        if isinstance(ln, tuple):
            ln, col = ln
        if b.get("center"):
            draw_text(d, x + w / 2, ty + i * (ls + 7 * s), ln, ls, col, anchor="mt")
        else:
            draw_text(d, x + 14 * s, ty + i * (ls + 7 * s), ln, ls, col)


def _perim_pt(x, y, w, h, t):
    per = 2 * (w + h)
    p = t * per
    if p < w:
        return (x + p, y)
    p -= w
    if p < h:
        return (x + w, y + p)
    p -= h
    if p < w:
        return (x + w - p, y + h)
    p -= w
    return (x, y + h - p)


def auto_route(src, dst, rects):
    """框间正交走廊路由：只允许水平/垂直段，端点吸附边框中点。rects 为角点坐标 (x0,y0,x1,y1)。"""
    sx, sy, sx1, sy1 = rects[src]
    dx, dy, dx1, dy1 = rects[dst]
    sw, sh, dw, dh = sx1 - sx, sy1 - sy, dx1 - dx, dy1 - dy
    scx, scy = sx + sw / 2, sy + sh / 2
    dcx, dcy = dx + dw / 2, dy + dh / 2
    if abs(scx - dcx) <= min(sw, dw) / 2 and (sy + sh <= dy or dy + dh <= sy):
        if sy + sh <= dy:
            return [(scx, sy + sh), (scx, dy)]
        return [(scx, sy), (scx, dy + dh)]
    if abs(scy - dcy) <= min(sh, dh) / 2 and (sx + sw <= dx or dx + dw <= sx):
        if sx + sw <= dx:
            return [(sx + sw, scy), (dx, scy)]
        return [(sx, scy), (dx + dw, scy)]
    if sy + sh <= dy:
        return [(scx, sy + sh), (scx, (sy + sh + dy) / 2), (dcx, (sy + sh + dy) / 2), (dcx, dy)]
    if dy + dh <= sy:
        return [(scx, sy), (scx, (dy + dh + sy) / 2), (dcx, (dy + dh + sy) / 2), (dcx, sy)]
    if sx + sw <= dx:
        return [(sx + sw, scy), ((sx + sw + dx) / 2, scy), ((sx + sw + dx) / 2, dcy), (dx, dcy)]
    return [(sx, scy), ((sx + dx + dw) / 2, scy), ((sx + dx + dw) / 2, dcy), (dx + dw, dcy)]


def draw_arrow(d, pts, s=1, color=LINE, dashed=False, width=2, label=None, lsize=14):
    pts = [(p[0] * s, p[1] * s) for p in pts]
    w = max(2, int(width * s))
    for i in range(len(pts) - 1):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        if dashed:
            ln = math.hypot(x2 - x1, y2 - y1)
            if ln == 0:
                continue
            ux, uy = (x2 - x1) / ln, (y2 - y1) / ln
            t = 0.0
            while t < ln:
                e = min(t + 8 * s, ln)
                d.line([x1 + ux * t, y1 + uy * t, x1 + ux * e, y1 + uy * e], fill=color, width=w)
                t = e + 6 * s
        else:
            d.line([x1, y1, x2, y2], fill=color, width=w)
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    ln = math.hypot(x2 - x1, y2 - y1) or 1e-6
    ux, uy = (x2 - x1) / ln, (y2 - y1) / ln
    ah, aw = 10 * s, 4.5 * s
    bx, by = x2 - ux * ah, y2 - uy * ah
    d.polygon([(x2, y2), (bx - uy * aw, by + ux * aw), (bx + uy * aw, by - ux * aw)], fill=color)
    if label:
        seg = max(range(len(pts) - 1), key=lambda i: math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]))
        mx = (pts[seg][0] + pts[seg + 1][0]) / 2
        my = (pts[seg][1] + pts[seg + 1][1]) / 2
        fs = lsize * s
        tw = text_w(label, fs) + 12 * s
        th = fs + 8 * s
        d.rounded_rectangle([mx - tw / 2, my - th / 2, mx + tw / 2, my + th / 2], radius=5 * s, fill=(255, 255, 255))
        draw_text(d, mx, my, label, fs, color, anchor="mm")


def _seg_hits_rect(p, q, r, shrink=3):
    x0, y0, x1, y1 = r[0] + shrink, r[1] + shrink, r[2] - shrink, r[3] - shrink
    if x1 <= x0 or y1 <= y0:
        return False
    if p[0] == q[0]:
        x = p[0]
        if x0 < x < x1:
            lo, hi = sorted((p[1], q[1]))
            return max(lo, y0) < min(hi, y1)
    if p[1] == q[1]:
        y = p[1]
        if y0 < y < y1:
            lo, hi = sorted((p[0], q[0]))
            return max(lo, x0) < min(hi, x1)
    return False


def render_step(step, s=1, with_arrows=True):
    img = Image.new("RGB", (W * s, H * s), BG)
    d = ImageDraw.Draw(img)
    draw_text(d, 40 * s, 24 * s, step["title"], 27 * s, INK, True)
    if step.get("sub"):
        draw_text(d, 40 * s, 62 * s, step["sub"], 16 * s, MUTED)
    n = step.get("n", 0)
    total = step.get("total", 0)
    if total:
        for i in range(total):
            cx = (W - 40 - (total - 1 - i) * 20) * s
            col = ACCENT if i < n else (209, 213, 219)
            d.ellipse([cx - 5 * s, 34 * s, cx + 5 * s, 44 * s], fill=col)
    rects = {b["id"]: box_rect(b) for b in step.get("boxes", [])}
    if with_arrows:
        for a in step.get("arrows", []):
            pts = a.get("pts") or auto_route(a["from"], a["to"], rects)
            draw_arrow(d, pts, s, a.get("color", LINE), a.get("dashed", False), a.get("width", 2), a.get("label"), a.get("lsize", 14))
    for b in step.get("boxes", []):
        draw_box(d, b, s)
    for nt in step.get("notes", []):
        fs = nt.get("size", 17) * s
        col = nt.get("color", INK)
        draw_text(d, nt["x"] * s, nt["y"] * s, nt["text"], fs, col, nt.get("bold", False), anchor=nt.get("anchor", "lt"))
    if step.get("draw"):
        step["draw"](d, s)
    return img


def check_step(step):
    """几何自检：框重叠/文字溢出/连线穿框/越界。返回问题列表。"""
    probs = []
    boxes = step.get("boxes", [])
    rects = {b["id"]: box_rect(b) for b in boxes}
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = rects[boxes[i]["id"]], rects[boxes[j]["id"]]
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                probs.append("框重叠: %s × %s" % (boxes[i]["id"], boxes[j]["id"]))
    for b in boxes:
        x, y, w, h = b["x"], b["y"], b["w"], b["h"]
        if x < 10 or y < 80 or x + w > W - 10 or y + h > H - 10:
            probs.append("越界: %s" % b["id"])
        ts = b.get("tsize", 19)
        ls = b.get("lsize", 16)
        need = 12 + (ts + 10 if b.get("title") else 0) + len(b.get("lines", [])) * (ls + 7) + 6
        if need > h:
            probs.append("高度不足: %s 需 %d 有 %d" % (b["id"], need, h))
        if b.get("title") and text_w(b["title"], ts, True) > w - 24:
            probs.append("标题超宽: %s" % b["id"])
        for ln in b.get("lines", []):
            t = ln[0] if isinstance(ln, tuple) else ln
            if text_w(t, ls) > w - 24:
                probs.append("行超宽: %s «%s»" % (b["id"], t))
    for a in step.get("arrows", []):
        pts = a.get("pts") or auto_route(a["from"], a["to"], rects)
        ends = {a.get("from"), a.get("to")}
        for bid, r in rects.items():
            if bid in ends:
                continue
            for k in range(len(pts) - 1):
                if _seg_hits_rect(pts[k], pts[k + 1], r):
                    probs.append("连线穿框: %s→%s 穿 %s" % (a.get("from"), a.get("to"), bid))
        for p in pts:
            if not (0 <= p[0] <= W and 0 <= p[1] <= H):
                probs.append("连线越界: %s→%s" % (a.get("from"), a.get("to")))
    return probs


def build_gif(slug, steps, outdir):
    work = os.path.join(TMP, slug)
    os.makedirs(work, exist_ok=True)
    for f in os.listdir(work):
        if f.endswith((".png", ".txt")):
            os.remove(os.path.join(work, f))
    lines = []
    for i, st in enumerate(steps):
        st = dict(st, n=i + 1, total=len(steps))
        p = os.path.join(work, "f%03d.png" % i)
        render_step(st).save(p)
        lines.append("file '%s'" % p.replace("\\", "/"))
        lines.append("duration %.2f" % st.get("dur", 2.4))
    lines.append("file '%s'" % p.replace("\\", "/"))  # 末帧保持
    lst = os.path.join(work, "frames.txt")
    with open(lst, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    pal = os.path.join(work, "pal.png")
    gif = os.path.join(outdir, "%s.gif" % slug)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-vf", "palettegen=stats_mode=diff", pal], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-i", pal, "-lavfi", "paletteuse=dither=bayer:bayer_scale=4", gif], check=True)
    return gif


def build_steps(slug, steps, outdir):
    """分步静态 PNG：读者滚动页面即可驻留思考，不依赖 GIF 循环播放。"""
    paths = []
    for i, st in enumerate(steps):
        st = dict(st, n=i + 1, total=len(steps))
        p = os.path.join(outdir, "%s_step%d.png" % (slug, i + 1))
        render_step(st).save(p)
        paths.append(p)
    return paths


def build_one(slug, check=False, gif=False):
    sys.path.insert(0, HERE)
    import specs
    sp = specs.SPECS[slug]
    probs = []
    for i, st in enumerate(sp["gif"]):
        probs += ["gif 步%d: %s" % (i + 1, p) for p in check_step(st)]
    probs += ["poster: %s" % p for p in check_step(sp["poster"])]
    if probs:
        for p in probs:
            print("  ! %s" % p)
        return False
    if check:
        print("[%s] 自检通过（%d 步）" % (slug, len(sp["gif"])))
        return True
    outdir = os.path.join(ASSETS, slug)
    os.makedirs(outdir, exist_ok=True)
    steps = build_steps(slug, sp["gif"], outdir)
    poster = os.path.join(outdir, "%s_poster.png" % slug)
    render_step(sp["poster"], s=2).save(poster)
    msg = "[%s] %d 步 PNG / poster 2400x1440" % (slug, len(steps))
    if gif:
        g = build_gif(slug, sp["gif"], outdir)
        msg += " / gif %.2f MB" % (os.path.getsize(g) / 1048576)
    print(msg)
    return True


def main():
    sys.path.insert(0, HERE)
    import specs
    args = sys.argv[1:]
    if not args or args == ["--list"]:
        for k in specs.SPECS:
            print(k)
        return 0
    check = "--check" in args
    gif = "--gif" in args
    targets = [a for a in args if not a.startswith("--")]
    if targets == ["all"]:
        targets = list(specs.SPECS)
    ok = True
    for t in targets:
        if t not in specs.SPECS:
            print("未知主题: %s" % t)
            ok = False
            continue
        ok = build_one(t, check, gif) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())