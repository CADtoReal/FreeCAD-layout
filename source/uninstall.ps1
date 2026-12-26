# 從這台電腦的 FreeCAD 移除按照我的繪圖習慣編排的模板
$ErrorActionPreference = "Stop"
$base = Join-Path $env:APPDATA "FreeCAD"
Write-Host ""
Write-Host "=== 移除 FreeCAD 的繪圖模板 ===" -ForegroundColor Cyan
Write-Host ""
# 只認 FreeCAD 主程式本身；freecad-mcp 之類的程式不算
if (Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Name -eq "FreeCAD" }) {
    Write-Host "請先關閉 FreeCAD，再重新執行移除。" -ForegroundColor Yellow
    exit 1
}
# 照備份把 user.cfg 裡的偏好設定改回安裝前的樣子
function Restore-Settings($dir) {
    $bak = Join-Path $dir "MyLayoutPanel_backup.json"
    $cfg = Join-Path $dir "user.cfg"
    if (-not (Test-Path $bak) -or -not (Test-Path $cfg)) { return $false }
    $items = [IO.File]::ReadAllText($bak) | ConvertFrom-Json
    $xml = New-Object System.Xml.XmlDocument
    $xml.PreserveWhitespace = $true
    $xml.Load($cfg)
    $root = $xml.DocumentElement
    $ns = $root.NamespaceURI
    $tags = @{ Bool = "FCBool"; Int = "FCInt"; Unsigned = "FCUInt"; Float = "FCFloat"; String = "FCText" }
    $inv = [Globalization.CultureInfo]::InvariantCulture
    foreach ($i in $items) {
        $node = $root
        foreach ($g in @("Root", "BaseApp", "Preferences") + $i.group.Split("/")) {
            $next = $null
            foreach ($c in $node.ChildNodes) {
                if ($c.LocalName -eq "FCParamGroup" -and $c.GetAttribute("Name") -eq $g) { $next = $c; break }
            }
            if ($null -eq $next) {
                $next = $xml.CreateElement("FCParamGroup", $ns)
                $next.SetAttribute("Name", $g)
                [void]$node.AppendChild($next)
            }
            $node = $next
        }
        $tag = $tags[$i.type]
        $el = $null
        foreach ($c in $node.ChildNodes) {
            if ($c.LocalName -eq $tag -and $c.GetAttribute("Name") -ceq $i.name) { $el = $c; break }
        }
        if ($null -eq $i.value) {
            if ($null -ne $el) { [void]$node.RemoveChild($el) }
            continue
        }
        if ($null -eq $el) {
            $el = $xml.CreateElement($tag, $ns)
            $el.SetAttribute("Name", $i.name)
            [void]$node.AppendChild($el)
        }
        if ($i.type -eq "String") { $el.InnerText = [string]$i.value }
        elseif ($i.type -eq "Bool") { $el.SetAttribute("Value", $(if ($i.value) { "1" } else { "0" })) }
        else { $el.SetAttribute("Value", [Convert]::ToString($i.value, $inv)) }
    }
    Copy-Item $cfg ($cfg + ".MyLayoutPanel_bak") -Force      # 改之前先留一份
    $set = New-Object System.Xml.XmlWriterSettings
    $set.Encoding = New-Object System.Text.UTF8Encoding($false)
    $w = [System.Xml.XmlWriter]::Create($cfg, $set)
    $xml.Save($w)
    $w.Close()
    Remove-Item $bak -Force
    return $true
}

$found = $false
$restored = $false
if (Test-Path $base) {
    foreach ($t in Get-ChildItem $base -Directory) {
        $dst = Join-Path $t.FullName "Mod\MyLayoutPanel"
        if (Test-Path $dst) {
            if (Restore-Settings $t.FullName) { $restored = $true }
            Remove-Item $dst -Recurse -Force
            Write-Host ("已移除：" + $dst) -ForegroundColor Green
            $found = $true
        }
    }
}
if (-not $found) { Write-Host "這台電腦沒有安裝過。" }
Write-Host ""
Write-Host "左側面板、圖示和中文名稱下次開 FreeCAD 就會恢復原狀。"
if ($restored) {
    Write-Host "背景顏色、零件顏色、滑鼠操作等設定也已改回安裝前的樣子。"
} elseif ($found) {
    Write-Host "找不到安裝前的設定備份，背景顏色、滑鼠操作等設定沒有更動；要改請到 FreeCAD 的「編輯 > 偏好設定」。"
}
