# -*- coding: utf-8 -*-
# 啟動 FreeCAD 時自動載入 按照我的繪圖習慣編排的工具面板
def _my_layout_panel_start():
    import os
    import FreeCAD
    p = os.path.join(FreeCAD.getUserAppDataDir(), "Mod", "MyLayoutPanel", "my_layout_panel.py")
    try:
        with open(p, encoding="utf-8") as f:
            code = f.read()
        exec(code, {"__name__": "my_layout_panel"})
    except Exception as e:
        FreeCAD.Console.PrintError("MyLayoutPanel: %s\n" % e)

from PySide import QtCore
QtCore.QTimer.singleShot(3000, _my_layout_panel_start)
