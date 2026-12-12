$root = "D:\notes\VitePress\rustsilk-docs\md\back-end\java"
$out = @()
Get-ChildItem $root -Recurse -Filter *.md | ForEach-Object {
  $lines = Get-Content $_.FullName -Encoding utf8
  $h2 = $lines | Where-Object { $_ -match '^## ' }
  $out += "=== $($_.Directory.Name)/$($_.Name)"
  $out += $h2
  # 检查导览句
  $hasTour = ($lines | Where-Object { $_ -match '本篇展开顺序|展开顺序|本篇顺序' }).Count
  $out += "  [tour-guide: $hasTour]"
}
$out | Set-Content "D:\notes\VitePress\rustsilk-docs\.h2-scan.txt" -Encoding utf8
Write-Output ("files scanned, output lines: " + $out.Count)
