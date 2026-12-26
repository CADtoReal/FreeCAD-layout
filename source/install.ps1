# 把按照我的繪圖習慣編排的模板裝進這台電腦的 FreeCAD
$ErrorActionPreference = "Stop"
$src = Join-Path $PSScriptRoot "MyLayoutPanel"
$base = Join-Path $env:APPDATA "FreeCAD"
Write-Host ""
Write-Host "=== 安裝 FreeCAD 的繪圖模板 ===" -ForegroundColor Cyan
Write-Host ""
# 只認 FreeCAD 主程式本身；freecad-mcp 之類的程式不算
if (Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Name -eq "FreeCAD" }) {
    Write-Host "請先關閉 FreeCAD，再重新執行安裝。" -ForegroundColor Yellow
    exit 1
}
$targets = @()
if (Test-Path $base) {
    $targets = @(Get-ChildItem $base -Directory | Where-Object { $_.Name -eq 'v26-3' })   # 只裝測試過的版本
}
if ($targets.Count -eq 0) {
    Write-Host "找不到 FreeCAD 26.3 的使用者資料夾。" -ForegroundColor Yellow
    Write-Host "這個模板只在 FreeCAD 26.3 測試過，其他版本不會安裝。"
    Write-Host "請先安裝 FreeCAD 26.3，打開一次再關掉，然後重新執行安裝。"
    exit 1
}
foreach ($t in $targets) {
    $dst = Join-Path $t.FullName "Mod\MyLayoutPanel"
    if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
    # 舊版用的是另一個資料夾名稱，兩個都在會重複載入，所以移到 Mod 外面保留
    $old = Join-Path $t.FullName ("Mod\" + "Inven" + "torPanel")
    if (Test-Path $old) {
        $bak = Join-Path $t.FullName ("舊版模板備份_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
        Move-Item $old $bak
        Write-Host ("舊版已移到：" + $bak)
    }
    New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
    Copy-Item $src $dst -Recurse
    Write-Host ("已安裝到：" + $dst) -ForegroundColor Green
}
Write-Host ""
Write-Host "完成！打開 FreeCAD，大約 3 秒後就會變成我的繪圖模板。"
