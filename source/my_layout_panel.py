# -*- coding: utf-8 -*-
import re
import math
# 按照我的繪圖習慣編排的左側版面：
#   左上：「繪圖工具」面板，零件設計 / 草圖的按鈕排成一格一格的小正方形圖示
#   左下：模型樹（顯示零件長出來的過程）
# 原本的零件設計 / 草圖工具列會縮到看不見，但 FreeCAD 仍照常控制它們，
# 所以進入草圖編輯時，草圖的按鈕也會自動出現在面板裡。

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtGui

RESET = False     # 改成 True 再執行一次 = 拿掉面板，把工具列還原成一般樣子

KEYWORDS = ("Part Design", "PartDesign", "Sketcher", "Sketch", "Assembly")
# 草圖編輯時的工具列，名稱裡沒有 Sketch，要直接列出來
EXACT_NAMES = ("Edit Mode", "Geometries", "Constraints", "B-Spline Tools", "Visual Helpers")
COLS = 6          # 每一排幾個按鈕
BTN = 34          # 按鈕大小（像素）
ICON = 24         # 圖示大小（像素）
TITLE = "繪圖工具"
NAME = "MyLayoutStylePanel"

USE_CUSTOM_ICONS = True   # False = 用 FreeCAD 原本的圖示
USE_MY_NAMES = True   # True = 指令名稱改用我習慣的中文用語；False = 用 FreeCAD 原本的名稱

# 指令名稱對照（FreeCAD 指令 → 我習慣的用語）
MY_NAMES = {
    # 零件設計：基本
    "PartDesign_Body": "新增本體",
    "PartDesign_NewSketch": "建立 2D 草圖",
    "Sketcher_NewSketch": "建立 2D 草圖",
    "Sketcher_EditSketch": "編輯草圖",
    "Sketcher_MapSketch": "重新定義草圖平面",
    "Sketcher_ReorientSketch": "重新定向草圖",
    "Sketcher_ValidateSketch": "檢查草圖",
    "Sketcher_MergeSketches": "合併草圖",
    "Sketcher_MirrorSketch": "鏡射草圖",
    "Part_CheckGeometry": "分析幾何",
    "PartDesign_SubShapeBinder": "衍生幾何",
    "PartDesign_Clone": "複製本體",
    # 零件設計：成形特徵
    "PartDesign_Pad": "擠出",
    "PartDesign_Revolution": "迴轉",
    "PartDesign_AdditiveLoft": "斷面混成",
    "PartDesign_AdditivePipe": "掃掠",
    "PartDesign_AdditiveHelix": "線圈",
    "PartDesign_CompPrimitiveAdditive": "基本形狀",
    "PartDesign_AdditiveBox": "方塊",
    "PartDesign_AdditiveCylinder": "圓柱",
    "PartDesign_AdditiveSphere": "球體",
    "PartDesign_AdditiveCone": "圓錐",
    "PartDesign_AdditiveEllipsoid": "橢球",
    "PartDesign_AdditiveTorus": "環形",
    "PartDesign_AdditivePrism": "角柱",
    "PartDesign_AdditiveWedge": "楔形",
    # 零件設計：切割特徵
    "PartDesign_Pocket": "擠出（切割）",
    "PartDesign_Hole": "孔",
    "PartDesign_Groove": "迴轉（切割）",
    "PartDesign_SubtractiveLoft": "斷面混成（切割）",
    "PartDesign_SubtractivePipe": "掃掠（切割）",
    "PartDesign_SubtractiveHelix": "線圈（切割）",
    "PartDesign_CompPrimitiveSubtractive": "基本形狀（切割）",
    "PartDesign_SubtractiveBox": "方塊（切割）",
    "PartDesign_SubtractiveCylinder": "圓柱（切割）",
    "PartDesign_SubtractiveSphere": "球體（切割）",
    "PartDesign_SubtractiveCone": "圓錐（切割）",
    "PartDesign_SubtractiveEllipsoid": "橢球（切割）",
    "PartDesign_SubtractiveTorus": "環形（切割）",
    "PartDesign_SubtractivePrism": "角柱（切割）",
    "PartDesign_SubtractiveWedge": "楔形（切割）",
    "PartDesign_Boolean": "組合",
    # 零件設計：放置特徵
    "PartDesign_Fillet": "圓角",
    "PartDesign_Chamfer": "倒角",
    "PartDesign_Draft": "面拔模",
    "PartDesign_Thickness": "薄殼",
    "PartDesign_Defeaturing": "移除面",
    # 零件設計：陣列
    "PartDesign_Mirrored": "鏡射",
    "PartDesign_LinearPattern": "矩形陣列",
    "PartDesign_PolarPattern": "環形陣列",
    "PartDesign_CircularPattern": "圓形陣列",
    "PartDesign_PathPattern": "沿路徑陣列",
    "PartDesign_PointPattern": "草圖驅動陣列",
    "PartDesign_MultiTransform": "多重陣列",
    # 工作特徵
    "PartDesign_Plane": "工作平面",
    "PartDesign_Line": "工作軸",
    "PartDesign_Point": "工作點",
    "PartDesign_CoordinateSystem": "使用者座標系統",
    "PartDesign_ShapeBinder": "參考幾何",
    # 草圖：編輯模式
    "Sketcher_LeaveSketch": "完成草圖",
    "Sketcher_ViewSketch": "觀看面",
    "Sketcher_ViewSection": "切割零件圖形",
    # 草圖：繪製
    "Sketcher_CreatePoint": "點",
    "Sketcher_CompLine": "線",
    "Sketcher_CreatePolyline": "連續線",
    "Sketcher_CreateLine": "線",
    "Sketcher_CompCreateArc": "弧",
    "Sketcher_CreateArc": "中心點弧",
    "Sketcher_Create3PointArc": "三點弧",
    "Sketcher_CreateArcOfEllipse": "橢圓弧",
    "Sketcher_CreateArcOfHyperbola": "雙曲線弧",
    "Sketcher_CreateArcOfParabola": "拋物線弧",
    "Sketcher_CompCreateConic": "圓",
    "Sketcher_CreateCircle": "中心點圓",
    "Sketcher_Create3PointCircle": "三點圓",
    "Sketcher_CreateEllipseByCenter": "橢圓",
    "Sketcher_CreateEllipseBy3Points": "三點橢圓",
    "Sketcher_CompCreateRectangles": "矩形",
    "Sketcher_CreateRectangle": "兩點矩形",
    "Sketcher_CreateRectangle_Center": "兩點中心矩形",
    "Sketcher_CreateOblong": "圓角矩形",
    "Sketcher_CompCreateRegularPolygon": "多邊形",
    "Sketcher_CreateTriangle": "多邊形（3 邊）",
    "Sketcher_CreateSquare": "多邊形（4 邊）",
    "Sketcher_CreatePentagon": "多邊形（5 邊）",
    "Sketcher_CreateHexagon": "多邊形（6 邊）",
    "Sketcher_CreateHeptagon": "多邊形（7 邊）",
    "Sketcher_CreateOctagon": "多邊形（8 邊）",
    "Sketcher_CreateRegularPolygon": "多邊形",
    "Sketcher_CompSlot": "槽",
    "Sketcher_CreateSlot": "中心到中心槽",
    "Sketcher_CreateArcSlot": "中心點弧槽",
    "Sketcher_CompCreateBSpline": "雲形線",
    "Sketcher_CreateBSpline": "雲形線（控制頂點）",
    "Sketcher_CreatePeriodicBSpline": "封閉雲形線（控制頂點）",
    "Sketcher_CreateBSplineByInterpolation": "雲形線（內插）",
    "Sketcher_CreatePeriodicBSplineByInterpolation": "封閉雲形線（內插）",
    "Sketcher_CreateText": "文字",
    "Sketcher_ToggleConstruction": "建構",
    # 草圖：尺寸與拘束
    "Sketcher_CompDimensionTools": "尺寸",
    "Sketcher_Dimension": "一般尺寸",
    "Sketcher_ConstrainDistanceX": "水平尺寸",
    "Sketcher_ConstrainDistanceY": "垂直尺寸",
    "Sketcher_ConstrainDistance": "對齊尺寸",
    "Sketcher_ConstrainRadiam": "半徑／直徑尺寸",
    "Sketcher_ConstrainRadius": "半徑尺寸",
    "Sketcher_ConstrainDiameter": "直徑尺寸",
    "Sketcher_ConstrainAngle": "角度尺寸",
    "Sketcher_ConstrainLock": "固定",
    "Sketcher_ConstrainCoincidentUnified": "重合",
    "Sketcher_CompHorVer": "水平／垂直",
    "Sketcher_ConstrainHorVer": "水平／垂直",
    "Sketcher_ConstrainHorizontal": "水平",
    "Sketcher_ConstrainVertical": "垂直",
    "Sketcher_ConstrainParallel": "平行",
    "Sketcher_ConstrainPerpendicular": "互垂",
    "Sketcher_ConstrainTangent": "相切／共線",
    "Sketcher_ConstrainEqual": "相等",
    "Sketcher_ConstrainSymmetric": "對稱",
    "Sketcher_ConstrainBlock": "固定（整條）",
    "Sketcher_CompToggleConstraints": "切換拘束",
    "Sketcher_ToggleDrivingConstraint": "從動尺寸",
    "Sketcher_ToggleActiveConstraint": "啟用／停用拘束",
    # 草圖：修改
    "Sketcher_CompCreateFillets": "圓角",
    "Sketcher_CreateFillet": "圓角",
    "Sketcher_CreateChamfer": "倒角",
    "Sketcher_CompCurveEdition": "修剪",
    "Sketcher_Trimming": "修剪",
    "Sketcher_Split": "分割",
    "Sketcher_Extend": "延伸",
    "Sketcher_CompExternal": "投影幾何圖形",
    "Sketcher_Projection": "投影幾何圖形",
    "Sketcher_Intersection": "投影切割邊",
    "Sketcher_CarbonCopy": "複製草圖",
    "Sketcher_Translate": "移動",
    "Sketcher_Rotate": "旋轉",
    "Sketcher_Scale": "比例",
    "Sketcher_Offset": "偏移",
    "Sketcher_Symmetry": "鏡射",
    "Sketcher_RemoveAxesAlignment": "移除軸對齊",
    # 草圖：雲形線
    "Sketcher_BSplineConvertToNURBS": "轉換為雲形線",
    "Sketcher_BSplineIncreaseDegree": "提高雲形線階數",
    "Sketcher_BSplineDecreaseDegree": "降低雲形線階數",
    "Sketcher_BSplineInsertKnot": "插入節點",
    "Sketcher_JoinCurves": "連接曲線",
    # 草圖：顯示輔助
    "Sketcher_SelectConstraints": "選取相關拘束",
    "Sketcher_SelectElementsAssociatedWithConstraints": "選取相關幾何",
    "Sketcher_ArcOverlay": "顯示圓弧輔助圓",
    "Sketcher_CompBSplineShowHideGeometryInformation": "雲形線資訊",
    "Sketcher_RestoreInternalAlignmentGeometry": "顯示內部幾何",
    "Sketcher_SwitchVirtualSpace": "切換虛擬空間",
    # 上方工具列：檔案、編輯
    "Std_New": "新建",
    "Std_Open": "開啟",
    "Std_Save": "儲存",
    "Std_Refresh": "更新",
    "Std_Cut": "剪下",
    "Std_Copy": "複製",
    "Std_Paste": "貼上",
    "Std_DlgMacroRecord": "錄製巨集",
    "Std_DlgMacroExecute": "巨集",
    "Std_DlgMacroExecuteDirect": "執行巨集",
    # 上方工具列：檢視
    "Std_ViewFitAll": "全部縮放",
    "Std_ViewFitSelection": "縮放選取",
    "Std_ViewGroup": "視圖方向",
    "Std_ViewIsometric": "等角視圖",
    "Std_ViewFront": "前視圖",
    "Std_ViewTop": "上視圖",
    "Std_ViewRight": "右視圖",
    "Std_ViewRear": "後視圖",
    "Std_ViewBottom": "下視圖",
    "Std_ViewLeft": "左視圖",
    "Std_AlignToSelection": "觀看面",
    "Std_DrawStyle": "視覺樣式",
    "Std_DrawStyleAsIs": "預設樣式",
    "Std_DrawStylePoints": "點",
    "Std_DrawStyleWireframe": "線架構",
    "Std_DrawStyleHiddenLine": "隱藏邊",
    "Std_DrawStyleNoShading": "無描影",
    "Std_DrawStyleShaded": "描影",
    "Std_DrawStyleFlatLines": "帶邊的描影",
    "Part_SelectFilter": "選取優先順序",
    "#頂點選取": "選取頂點",
    "#邊選取": "選取邊",
    "#面選取": "選取面",
    "#無選取篩選": "選取全部",
    "Std_Measure": "測量",
    "Std_MassProperties": "物理性質",
    # 上方工具列：結構
    "Std_Part": "新增零件",
    "Part_Datums": "工作特徵",
    "Part_CoordinateSystem": "使用者座標系統",
    "Part_DatumPlane": "工作平面",
    "Part_DatumLine": "工作軸",
    "Part_DatumPoint": "工作點",
    "Std_Group": "新資料夾",
    "Std_LinkActions": "連結",
    "Std_LinkMake": "建立連結",
    "Std_LinkMakeRelative": "建立子連結",
    "Std_LinkReplace": "以連結取代",
    "Std_LinkUnlink": "中斷連結",
    "Std_LinkImport": "匯入連結",
    "Std_LinkImportAll": "匯入所有連結",
    "Std_VarSet": "參數集",
    "Std_WhatsThis": "這是什麼？",
    # 上方選單：選單名稱
    "&File": "檔案",
    "&Edit": "編輯",
    "&View": "檢視",
    "&Tools": "工具",
    "&Macro": "巨集",
    "&Sketch": "2D 草圖",
    "S&ketch": "2D 草圖",
    "Geometries": "繪製",
    "Constraints": "拘束",
    "Sketcher Tools": "修改",
    "B-Spline Tools": "雲形線",
    "Visual Helpers": "顯示輔助",
    "&Part Design": "零件特徵",
    "&Windows": "視窗",
    "&Help": "說明",
    # 檔案
    "Std_CloseActiveWindow": "關閉",
    "Std_CloseAllWindows": "全部關閉",
    "Std_SaveAs": "另存新檔...",
    "Std_SaveCopy": "儲存複本...",
    "Std_SaveAll": "全部儲存",
    "Std_Revert": "回復",
    "Std_Import": "匯入...",
    "Std_Export": "匯出...",
    "Std_MergeProjects": "合併文件",
    "Std_ProjectInfo": "iProperties",
    "Std_Print": "列印...",
    "Std_PrintPreview": "預覽列印",
    "Std_PrintPdf": "匯出為 PDF...",
    "Std_Quit": "結束",
    "#開啟最近的(R)": "最近使用的文件",
    # 編輯
    "PartDesign_DuplicateSelection": "複製物件",
    "Std_Delete": "刪除",
    "Std_BoxSelection": "窗選",
    "Std_BoxElementSelection": "窗選元素",
    "Std_SelectAll": "全選",
    "Std_TransformManip": "自由移動",
    "Std_Placement": "位置",
    "Std_Alignment": "對齊...",
    "Std_Properties": "性質",
    "Std_Edit": "編輯特徵",
    "Create": "建立",
    "Std_AnnotationLabel": "註解",
    "Std_TextDocument": "文字",
    "Std_DlgPreferences": "應用程式選項...",
    # 檢視
    "Std_ViewCreate": "新視窗",
    "Std_OrthographicCamera": "正投影相機",
    "Std_PerspectiveCamera": "透視相機",
    "Standard &Views": "視圖方向",
    "A&xonometric": "軸測視圖",
    "Std_ViewDimetric": "二等角視圖",
    "Std_ViewTrimetric": "不等角視圖",
    "Std_ViewHome": "主視圖",
    "Std_ViewRotateLeft": "向左旋轉",
    "Std_ViewRotateRight": "向右旋轉",
    "Std_SelBoundingBox": "邊界框",
    "&Zoom": "縮放",
    "Std_ViewZoomIn": "放大",
    "Std_ViewZoomOut": "縮小",
    "Std_ViewBoxZoom": "縮放視窗",
    "#繪製樣式(D)": "視覺樣式",
    "Std_AxisCross": "顯示座標軸",
    "Std_ToggleClipPlane": "剖切平面",
    "V&isibility": "可見性",
    "Std_ToggleVisibility": "可見性",
    "Std_ShowSelection": "顯示",
    "Std_HideSelection": "隱藏",
    "Std_SelectVisibleObjects": "選取可見物件",
    "Std_ShowObjects": "全部顯示",
    "Std_HideObjects": "全部隱藏",
    "Std_SetMaterial": "材料",
    "Std_SetAppearance": "外觀",
    "Std_ToggleTransparency": "透明",
    "Std_ToolBarMenu": "工具列",
    "Std_DockViewMenu": "使用者介面",
    # 工具
    "Std_AddonMgr": "增益集管理員",
    "Std_AddonMgrPip": "Python 套件管理員",
    "Std_UnitsCalculator": "單位計算器",
    "Std_ViewScreenShot": "儲存影像...",
    "Std_DlgParameter": "進階參數",
    "Std_DlgCustomize": "自訂...",
    # 零件特徵
    "Additive Features": "增加材料",
    "Subtractive Features": "移除材料",
    "Dress-Up Features": "放置特徵",
    "Transformation Features": "陣列",
    "#加成基本體": "基本形狀",
    "#減成基本體": "基本形狀（切割）",
    "PartDesign_WizardShaft": "軸元件產生器",
    "PartDesign_InvoluteGear": "正齒輪",
    # 視窗
    "Std_ActivateNextWindow": "下一個",
    "Std_ActivatePrevWindow": "上一個",
    "Std_TileWindows": "並排",
    "Std_CascadeWindows": "重疊排列",
    "Std_Windows": "更多視窗...",
    # 說明
    "Std_FreeCADUserHub": "說明主題",
    # 右鍵選單（模型樹 / 3D 畫面）
    "#作用中主體": "作用中本體",
    "Std_ToggleFreeze": "凍結",
    "Std_ToggleSelectability": "啟用選取",
    "Std_TreeSelectAllInstances": "選取所有副本",
    "Std_TreeSelection": "在瀏覽器中尋找",
    "#表示式動作": "運算式",
    "#拷貝選擇的部分": "複製選取的運算式",
    "#拷貝作業中文件": "複製作用中文件的運算式",
    "#拷貝所有文件": "複製所有文件的運算式",
    "Link Actions": "連結",
    "#鏈結群組": "連結群組",
    "#在樹狀檢視圖中顯示隱藏項目": "在瀏覽器中顯示隱藏項目",
    "#在樹狀圖中切換可見性": "在瀏覽器中切換可見性",
    "#將相依物件增加到選擇": "選取相依物件",
    "#標記為重新計算": "標記為需要更新",
    "#重新計算物件": "更新",
    "#樹狀設定": "瀏覽器設定",
    "Standard Views": "視圖方向",
    "#文件視窗(o)": "視窗配置",
    # 右鍵選單：特徵
    "#設定面色彩": "面外觀",
    "PartDesign_MoveTip": "將零件結尾移到此處",
    "PartDesign_MoveFeature": "移至其他本體…",
    "PartDesign_MoveFeatureInTree": "重新排序特徵…",
    "Std_ToggleSuppress": "抑制特徵",
    "#使用中文件": "作用中文件",
    "#明確選擇": "選取其他",
    "Std_ClarifySelection": "選取其他",
    # 右鍵選單：草圖
    "#編輯依附": "重新定義草圖平面",
    "Sketcher_DeleteAllGeometry": "刪除所有幾何圖形",
    "Sketcher_CopyClipboard": "複製",
    "Sketcher_Cut": "剪下",
    "Sketcher_Paste": "貼上",
    "#編輯數值": "編輯尺寸",
    "#切換驅動/參考": "從動尺寸",
    "#停用": "停用拘束",
    "#選擇元件": "選取幾何",
    "#置中草圖": "置中檢視",
    # ---- 組合（組裝工作台）----
    "&Assembly": "組合",
    "#組立(A)": "組合",
    "Assembly_CreateAssembly": "新建組合",
    "Assembly_Insert": "放置元件",
    "#插入組件": "放置元件",
    "#新零件": "建立元件",
    "Part_LinkArrays": "陣列元件",
    "Part_LinkArrayLinear": "矩形陣列元件",
    "Part_LinkArrayPolar": "環形陣列元件",
    "Part_LinkArrayCircular": "圓形陣列元件",
    "Part_LinkArrayPath": "沿路徑陣列元件",
    "Part_LinkArrayPoint": "沿點陣列元件",
    "Assembly_SolveAssembly": "更新組合",
    "Assembly_CreateView": "分解視圖",
    "Assembly_CreateSnapshot": "位置快照",
    "Assembly_CreateSimulation": "動態模擬",
    "Assembly_CreateBom": "材料表",
    "Assembly_LinkSelectLinked": "前往組合",
    "Assembly_SelectJointsOfComponent": "選取元件的拘束",
    "Assembly_ToggleGrounded": "接地",
    "Assembly_CreateJointRigidGroup": "剛性群組",
    "Assembly_CreateJointFixed": "剛性接合",
    "Assembly_CreateJointRevolute": "旋轉接合",
    "Assembly_CreateJointCylindrical": "圓柱接合",
    "Assembly_CreateJointSlider": "滑動接合",
    "Assembly_CreateJointBall": "球形接合",
    "Assembly_CreateJointDistance": "貼合拘束",
    "Assembly_CreateJointParallel": "平行拘束",
    "Assembly_CreateJointPerpendicular": "垂直拘束",
    "Assembly_CreateJointAngle": "角度拘束",
    "Assembly_CreateJointRackPinion": "齒條與小齒輪",
    "Assembly_CreateJointScrew": "螺旋運動",
    "Assembly_CreateJointGearBelt": "齒輪／皮帶運動",
    "#齒輪接頭": "齒輪運動",
    "#皮帶接頭": "皮帶運動",
}
MY_BACKGROUND = True  # True = 3D 畫面背景用淺藍色漸層（上淺下深）
BG_TOP = (232, 239, 248)       # 背景上方顏色 (R, G, B)
BG_BOTTOM = (150, 175, 210)    # 背景下方顏色 (R, G, B)
MY_PART_COLOR = True     # True = 新零件預設用淺灰色
PART_COLOR = (196, 201, 207)   # 零件顏色 (R, G, B)：帶一點冷色的淺灰
PART_EDGE_COLOR = (42, 42, 42) # 零件邊線顏色
PART_SHININESS = 50            # 光澤度 0～100
MY_SKETCH_HABITS = True  # True = 草圖操作改成我的習慣（連續畫、標尺寸馬上輸入、Esc 不會離開草圖）
HIDE_NOTIFICATION_BUTTON = True  # True = 藏起右下角的「0」通知按鈕（藍色小方塊＋數字）
HIDE_NAV_STYLE_BUTTON = True  # True = 藏起右下角「滑鼠操作方式」選單（Revit / CAD / Blender…），固定用我習慣的按法
MY_MOUSE = True          # True = 滑鼠：中鍵拖曳平移、滾輪縮放、Shift＋中鍵旋轉
MY_ORBIT = True          # True = 自由旋轉、繞滑鼠按下的點旋轉、不顯示旋轉中心小球
LEFT_DRAG_PAN = True           # True = 左鍵拖曳也可以平移（左鍵單點照樣選取；畫草圖時不平移）
MIDDLE_DRAG_ROTATE = False     # False = 中鍵平移、Shift＋中鍵旋轉；True = 中鍵直接旋轉
MY_FKEYS = True          # True = 按住 F4＋左鍵拖曳旋轉、F2＋左鍵平移、F3＋左鍵上下拖曳縮放
DECIMALS = 2                   # 數值顯示的小數位數（預設 2 位）
MY_FEATURE_LABELS = True # True = 新特徵在模型樹叫「擠出1、草圖1、圓角1…」
NEW_DOC_LABEL = "零件"          # 按「新建」時文件叫「零件1、零件2…」；空字串 = 不改
FINISH_SKETCH_BUTTON = True    # True = 畫草圖時左側面板上方出現「完成草圖」大按鈕
FINISH_SKETCH_IN_MENU = True   # True = 草圖右鍵選單最上面加「完成草圖」
ISO_AFTER_SKETCH = True        # True = 完成草圖後轉成等角視圖
AUTO_SKETCH_ON_NEW = True      # True = 按「新建」時自動建立本體，並在 XY 平面進入草圖
HIDE_PROPERTY_VIEW = True  # True = 隱藏模型樹下方的屬性面板（檢視 / 資料）
HIDE_SKETCH_TASKS = True  # True = 畫草圖時也隱藏右邊的「任務」面板，拘束狀態改顯示在下方狀態列
HIDE_IDLE_TASKS = True    # True = 沒在做草圖 / 特徵時，自動隱藏右邊的「任務」面板

# 上方的一般工具列：只換圖示，位置不動
TOP_NAMES = ("File", "Edit", "Clipboard", "Macro", "View", "Individual Views", "Structure", "Help")
# 沒有指令名稱的按鈕，用文字對應圖示
TEXT_ICONS = {"復原": "Std_Undo", "重做": "Std_Redo", "頂點選取": "Sel_Vertex",
              "邊選取": "Sel_Edge", "面選取": "Sel_Face", "無選取篩選": "Sel_None",
              "插入組件": "Assembly_InsertLink", "放置元件": "Assembly_InsertLink",
              "新零件": "Assembly_InsertNewPart", "建立元件": "Assembly_InsertNewPart",
              "齒輪接頭": "Assembly_CreateJointGears", "齒輪運動": "Assembly_CreateJointGears",
              "皮帶接頭": "Assembly_CreateJointBelt", "皮帶運動": "Assembly_CreateJointBelt"}

mw = Gui.getMainWindow()

import os
import glob


def find_icon_dir():
    cands = [os.path.join(App.getUserAppDataDir(), "Mod", "MyLayoutPanel", "icons")]
    for d in cands:
        if os.path.isdir(d):
            return d
    return None


ICON_DIR = find_icon_dir()
ICON_CACHE = {}
if not hasattr(App, "_MyLayoutOrigIcons"):
    App._MyLayoutOrigIcons = {}     # 原本的圖示，還原時用


def custom_icon(name):
    if not USE_CUSTOM_ICONS or not ICON_DIR or not name:
        return None
    if name not in ICON_CACHE:
        p = os.path.join(ICON_DIR, name + ".svg")
        ICON_CACHE[name] = QtGui.QIcon(p) if os.path.isfile(p) else None
    return ICON_CACHE[name]


def icon_for(a):
    ic = custom_icon(a.objectName())
    if ic is None:
        t = a.text().split("(")[0].replace("&", "").strip()
        if t in TEXT_ICONS:
            ic = custom_icon(TEXT_ICONS[t])
    return ic


def task_dock():
    for d in mw.findChildren(QtGui.QDockWidget):
        if d.objectName() in ("Std_TaskView", "TaskView") or d.windowTitle() in ("任務", "Tasks"):
            return d
    return None


def sync_task_dock():
    """沒有進行中的草圖 / 特徵對話框時，把任務面板藏起來；有的話就顯示。"""
    if not HIDE_IDLE_TASKS:
        return
    d = task_dock()
    if d is None:
        return
    want = bool(Gui.Control.activeDialog())
    if HIDE_SKETCH_TASKS and sketch_in_edit():
        want = False
    if d.isVisible() != want:
        d.setVisible(want)
    # 面板一跳出來就馬上檢查，不用等下一輪（避免畫草圖時閃一下）
    if not d.property("inv_vis_hook"):
        d.setProperty("inv_vis_hook", True)
        d.visibilityChanged.connect(
            lambda vis: vis and QtCore.QTimer.singleShot(0, sync_task_dock))
    update_dof_label()


def _dof_label():
    lab = getattr(App, "_MyLayoutDofLabel", None)
    try:
        if lab is not None:
            lab.objectName()
            return lab
    except Exception:
        pass
    lab = QtGui.QLabel()
    lab.setObjectName("MyLayoutDofLabel")
    lab.setStyleSheet("QLabel { padding: 0 10px; font-weight: bold; }")
    mw.statusBar().addPermanentWidget(lab, 0)
    App._MyLayoutDofLabel = lab
    return lab


def update_dof_label():
    """畫草圖時，在下方狀態列顯示「未完全拘束，還需 N 個尺寸／拘束」。"""
    if not HIDE_SKETCH_TASKS or not sketch_in_edit():
        lab = getattr(App, "_MyLayoutDofLabel", None)
        if lab is not None:
            try:
                lab.hide()
            except Exception:
                pass
        return
    d = task_dock()
    parts = []
    if d is not None:
        for name in ("labelStatus", "labelStatusLink"):
            w = d.findChild(QtGui.QLabel, name)
            if w is not None and w.text():
                parts.append(re.sub(r"<[^>]+>", "", w.text()).strip())
    text = "".join(p for p in parts if p)
    lab = _dof_label()
    if lab.text() != text:
        lab.setText(text)
        full = "完全拘束" in text and "未完全" not in text
        lab.setStyleSheet("QLabel { padding: 0 10px; font-weight: bold; color: %s; }"
                          % ("#3a9a3a" if full else "#2f7fd8"))
    lab.setVisible(bool(text))


def property_views():
    return [w for w in mw.findChildren(QtGui.QWidget)
            if "PropertyView" in w.metaObject().className()]


def sync_property_view():
    if not HIDE_PROPERTY_VIEW:
        return
    for w in property_views():
        if w.isVisible():
            w.hide()


def set_icon(a, ic):
    """FreeCAD 有時會自己改圖示（例如草圖切換建構線模式），所以每次檢查都重新套用。"""
    if ic is not None and a.icon().cacheKey() != ic.cacheKey():
        App._MyLayoutOrigIcons.setdefault(id(a), (a, a.icon()))
        a.setIcon(ic)


if not hasattr(App, "_MyLayoutOrigText"):
    App._MyLayoutOrigText = {}


def set_name(a, group_subs=None):
    """把指令名稱換成我習慣的用語；提示裡保留 FreeCAD 原名方便查資料。"""
    if not USE_MY_NAMES:
        return
    key = a.objectName() or ("#" + a.text().replace("&", "").strip())
    new = None
    if group_subs:
        # 下拉按鈕：FreeCAD 會把它的名稱改成目前選到那一項的名稱，跟著換
        for m in group_subs:
            orig = App._MyLayoutOrigText.get(m.objectName(), (None,))[0]
            if orig and a.text() == orig:
                new = MY_NAMES.get(m.objectName())
                break
        if new is None and a.text() in [m.text() for m in group_subs]:
            return
    if new is None:
        new = MY_NAMES.get(key)
    if new is None and key.startswith("#編輯") and "(" not in key and "草圖" not in key \
            and len(key) <= 12:
        new = "編輯特徵"     # 右鍵的「編輯墊體」「編輯圓角」…一律叫「編輯特徵」
    if not new:
        return
    if a.text() == new or (a.text().startswith(new + "(&") and a.text().endswith(")")):
        return
    if key not in App._MyLayoutOrigText:
        App._MyLayoutOrigText[key] = (a.text(), a.toolTip(), a.statusTip(), a)
    orig_full = App._MyLayoutOrigText[key][0]
    orig = orig_full.replace("&", "")
    m_acc = re.search(r"\(&\w\)", orig_full)
    if m_acc and m_acc.group() not in new:
        new_text = new + m_acc.group()
    else:
        new_text = new
    if a.text() == new_text:
        return
    a.setText(new_text)
    tip = new if orig == new else "%s\n（FreeCAD 原名：%s）" % (new, orig)
    a.setToolTip(tip)
    a.setStatusTip(tip)


def walk_menu(menu, depth=0):
    if depth > 4:
        return
    for a in menu.actions():
        if a.isSeparator():
            continue
        set_name(a)
        if a.menu() is not None:
            walk_menu(a.menu(), depth + 1)


def apply_menu_names():
    """上方選單也換成我習慣的用語。"""
    if not USE_MY_NAMES:
        return
    for a in mw.menuBar().actions():
        set_name(a)
        if a.menu() is not None:
            walk_menu(a.menu())


# ---- 標註尺寸：點圓周＋直線時，改成標圓心到直線的距離----
DIM_CIRCLE_FROM_CENTER = True
if not hasattr(App, "_InvConstrCount"):
    App._InvConstrCount = {}      # 草圖 → 上次看到的約束數量
App._InvNewConstr = None          # (文件, 草圖, 約束編號, 時間)：剛新增的約束


def _sketch_geo(s, gid):
    if gid >= 0:
        return s.Geometry[gid] if gid < len(s.Geometry) else None
    ext = getattr(s, "ExternalGeo", None)
    if ext is not None and -gid - 1 < len(ext):
        return ext[-gid - 1]
    return None


def _is_round(g):
    n = type(g).__name__
    return n in ("Circle", "ArcOfCircle")


def _is_line(g):
    return type(g).__name__ in ("LineSegment", "Line")


class _DimWatch(object):
    """記下草圖剛新增的約束是哪一個（之後跳出輸入尺寸的對話框時用）。"""
    def slotChangedObject(self, obj, prop):
        try:
            if prop != "Constraints" or obj.TypeId != "Sketcher::SketchObject":
                return
            key = (obj.Document.Name, obj.Name)
            n = len(obj.Constraints)
            prev = App._InvConstrCount.get(key)
            App._InvConstrCount[key] = n
            if prev is not None and n == prev + 1:
                import time
                App._InvNewConstr = (key[0], key[1], n - 1, time.time())
        except Exception:
            pass


def install_dim_watch():
    remove_dim_watch()
    if not (DIM_CIRCLE_FROM_CENTER or DIM_REDUNDANT_AS_REFERENCE):
        return
    App._InvDimWatch = _DimWatch()
    App.addDocumentObserver(App._InvDimWatch)


def remove_dim_watch():
    w = getattr(App, "_InvDimWatch", None)
    if w is not None:
        try:
            App.removeDocumentObserver(w)
        except Exception:
            pass
        App._InvDimWatch = None


def remember_constraint_count():
    """面板每次檢查時，記下正在編輯的草圖有幾個約束。"""
    try:
        gd = Gui.ActiveDocument
        vp = gd.getInEdit() if gd else None
        if vp is not None and vp.Object.TypeId == "Sketcher::SketchObject":
            s = vp.Object
            App._InvConstrCount[(s.Document.Name, s.Name)] = len(s.Constraints)
    except Exception:
        pass


# ---- 互相牽制的尺寸：以先標的為主，後標的自動變成參考尺寸，顯示成 (括號)，跟著換算 ----
DIM_REDUNDANT_AS_REFERENCE = True


def _bad_constraints(s):
    """目前互相牽制的約束編號（從 1 開始）。"""
    return set(s.RedundantConstraints) | set(s.ConflictingConstraints) | set(s.PartiallyRedundantConstraints)


def _round_line_dim(s, idx):
    """第 idx 個約束如果是「圓周到直線」的距離，回傳 (圓, 直線)；不是就回傳 None。"""
    c = s.Constraints[idx]
    if c.Type != "Distance" or c.FirstPos != 0 or c.SecondPos != 0 or c.Second == -2000:
        return None
    g1, g2 = _sketch_geo(s, c.First), _sketch_geo(s, c.Second)
    if _is_round(g1) and _is_line(g2):
        return c.First, c.Second
    if _is_line(g1) and _is_round(g2):
        return c.Second, c.First
    return None


def _center_already_fixed(s, idx, rnd, ln, dist):
    """圓的大小還沒固定時，「圓周到直線」看不出互相牽制（圓可以變大變小來配合），換成圓心才會牽制。
    在這裡先試加一條「圓心到直線」看會不會牽制，試完馬上拿掉。
    圓的大小已經有別的約束時不試（結果不能分辨），交給 _convert_to_center 在換完之後檢查。"""
    for i, c in enumerate(s.Constraints):
        if i != idx and c.Driving and any(
                g == rnd and p != 3 for g, p in ((c.First, c.FirstPos), (c.Second, c.SecondPos),
                                                 (c.Third, c.ThirdPos))):
            return False
    import Sketcher
    key = (s.Document.Name, s.Name)
    before = _bad_constraints(s)
    n = len(s.Constraints)
    fixed = False
    try:
        s.addConstraint(Sketcher.Constraint("Distance", rnd, 3, ln, dist))
        s.solve()
        fixed = bool(_bad_constraints(s) - before)
    finally:
        while len(s.Constraints) > n:
            s.delConstraint(len(s.Constraints) - 1)
        s.solve()
        App._InvConstrCount[key] = n
        App._InvNewConstr = None
    return fixed


def redundant_dim_to_reference(dialog):
    """輸入尺寸的對話框跳出來時：如果剛加的尺寸跟已有尺寸互相牽制，把它改成參考尺寸並直接關掉對話框。
    回傳 True 表示已處理。"""
    import time
    if not DIM_REDUNDANT_AS_REFERENCE or not sketch_in_edit():
        return False
    rec = App._InvNewConstr
    if rec is None or time.time() - rec[3] > 3:
        return False
    if not dialog.findChildren(QtGui.QAbstractSpinBox):
        return False
    doc = App.getDocument(rec[0])
    s = doc.getObject(rec[1]) if doc else None
    idx = rec[2]
    if s is None or idx != len(s.Constraints) - 1:
        return False
    c = s.Constraints[idx]
    if not c.Driving:
        return False
    try:
        s.solve()
        bad = _bad_constraints(s)
    except Exception:
        return False
    if (idx + 1) not in bad:          # 這些清單是從 1 開始編號
        return False
    App._InvNewConstr = None
    rl = _round_line_dim(s, idx) if DIM_CIRCLE_FROM_CENTER else None
    try:
        s.setDriving(idx, False)
        s.solve()
    except Exception as e:
        App.Console.PrintWarning("改成參考尺寸失敗：%s\n" % e)
        return False
    App.Console.PrintMessage("這個尺寸跟已標的尺寸互相牽制，已改成參考尺寸（括號），會跟著第一個尺寸換算。\n")
    if rl is not None:                # 從圓周標的：參考尺寸也要從圓心量
        App._InvPendingDim = (dialog, (s.Document.Name, s.Name, idx, rl[0], rl[1], c.Name), [])
    QtCore.QTimer.singleShot(0, dialog.accept)   # 參考尺寸不用輸入數值
    return True


def circle_dim_to_center(dialog):
    """輸入尺寸的對話框跳出來時：如果剛建立的是「圓周到直線」的距離，改成「圓心到直線」。"""
    import time
    if not DIM_CIRCLE_FROM_CENTER or not sketch_in_edit():
        return
    rec = App._InvNewConstr
    if rec is None or time.time() - rec[3] > 3:
        return
    App._InvNewConstr = None
    doc = App.getDocument(rec[0])
    s = doc.getObject(rec[1]) if doc else None
    if s is None or rec[2] != len(s.Constraints) - 1:
        return
    c = s.Constraints[rec[2]]
    rl = _round_line_dim(s, rec[2])
    if rl is None:
        return
    rnd, ln = rl
    # 圓心到直線的垂直距離
    p = s.getPoint(rnd, 3)
    a, b = s.getPoint(ln, 1), s.getPoint(ln, 2)
    d = b - a
    if d.Length < 1e-9:
        return
    dist = abs((p - a).cross(d).Length) / d.Length
    # 對話框開著的時候不能動約束（FreeCAD 的對話框還拿著原本那個約束，換掉會讓輸入的值套不上去）。
    # 先把對話框的數字換成圓心距離；按 OK 之後，再把約束換成「圓心到直線」，值用你輸入的數字。
    boxes = dialog.findChildren(QtGui.QAbstractSpinBox)
    if boxes:
        le = boxes[0].lineEdit()
        le.setText("%.2f mm" % dist)
        le.selectAll()
    info = (s.Document.Name, s.Name, rec[2], rnd, ln, c.Name)
    App._InvPendingDim = (dialog, info, boxes)
    if DIM_REDUNDANT_AS_REFERENCE and _center_already_fixed(s, rec[2], rnd, ln, dist):
        QtCore.QTimer.singleShot(0, dialog.accept)   # 會變成參考尺寸，不用輸入數值


def dim_dialog_hidden(dialog):
    """對話框關閉的那一刻（FreeCAD 套用數值之前）：記下你輸入的數字，交給外掛處理。"""
    pend = getattr(App, "_InvPendingDim", None)
    if pend is None or pend[0] is not dialog:
        return
    App._InvPendingDim = None
    _, info, boxes = pend
    if dialog.result() != QtGui.QDialog.Accepted:
        return
    typed = None
    try:
        txt = boxes[0].lineEdit().text().strip() if boxes else ""
        q = App.Units.Quantity(txt)
        if q.Unit == App.Units.Quantity("1 mm").Unit:
            typed = float(q.getValueAs("mm"))
        else:
            typed = float(q.Value)     # 沒打單位就當 mm
    except Exception:
        typed = None
    # FreeCAD 接著會把對話框的數字套到原本的「圓周到直線」約束上；數字跳太多時會解不出來而失敗。
    # 先把對話框換回目前的邊緣距離（等於不改），讓那一步一定成功，之後再換成你輸入的圓心距離。
    try:
        doc = App.getDocument(info[0])
        cur = doc.getObject(info[1]).Constraints[info[2]].Value
        if boxes and typed is not None:
            boxes[0].lineEdit().setText("%.10g mm" % cur)
    except Exception:
        pass
    QtCore.QTimer.singleShot(0, lambda: _convert_to_center(info, typed))


def _convert_to_center(info, typed=None):
    doc_name, sk_name, idx, rnd, ln, cname = info
    doc = App.getDocument(doc_name)
    s = doc.getObject(sk_name) if doc else None
    if s is None or idx >= len(s.Constraints):
        return
    c = s.Constraints[idx]
    if c.Type != "Distance" or c.FirstPos != 0 or {c.First, c.Second} != {rnd, ln}:
        return
    # 先用目前的圓心距離換成「圓心到直線」（圖形不會動），再套用你輸入的數字
    p = s.getPoint(rnd, 3)
    a, b = s.getPoint(ln, 1), s.getPoint(ln, 2)
    d = b - a
    now = abs((p - a).cross(d).Length) / d.Length if d.Length > 1e-9 else c.Value
    value = typed if (typed is not None and typed > 0) else now
    import Sketcher
    new = Sketcher.Constraint("Distance", rnd, 3, ln, now)
    new.Name = c.Name
    for attr in ("IsActive", "Driving"):
        try:
            setattr(new, attr, getattr(c, attr))
        except Exception:
            pass
    before = _bad_constraints(s)
    doc.openTransaction("尺寸改成從圓心量")
    lst = list(s.Constraints)
    lst[idx] = new
    s.Constraints = lst
    App._InvConstrCount[(doc_name, sk_name)] = len(lst)
    try:
        s.solve()
    except Exception:
        pass
    # 換成圓心之後才互相牽制：以先標的為主，這一個改成參考尺寸（括號）
    if DIM_REDUNDANT_AS_REFERENCE and s.Constraints[idx].Driving and _bad_constraints(s) - before:
        try:
            s.setDriving(idx, False)
            s.solve()
        except Exception as e:
            App.Console.PrintWarning("改成參考尺寸失敗：%s\n" % e)
    if not s.Constraints[idx].Driving:
        doc.commitTransaction()
        doc.recompute()
        App.Console.PrintMessage("這個尺寸跟已標的尺寸互相牽制，已改成從圓心量的參考尺寸（括號）：%.2f mm\n" % now)
        return
    ok = True
    if abs(value - now) > 1e-7:
        try:
            s.setDatum(idx, App.Units.Quantity("%.10g mm" % value))
        except Exception:
            ok = False
    doc.commitTransaction()
    doc.recompute()
    if ok:
        App.Console.PrintMessage("尺寸已改成從圓心量到直線：%.2f mm\n" % value)
    else:
        App.Console.PrintWarning("尺寸已改成從圓心量，但 %.2f mm 解不出來，先保留 %.2f mm；請點兩下尺寸再改一次\n"
                                 % (value, now))


# ---- 任務面板（圓角、擠出……）的「確定／取消」放到最下面----
TASK_BUTTONS_AT_BOTTOM = True


def _layout_holding(lay, w):
    """找出直接裝著 w 的那一層排版（可能包在子排版裡）。"""
    if lay is None:
        return None
    if lay.indexOf(w) >= 0:
        return lay
    for i in range(lay.count()):
        sub = lay.itemAt(i).layout()
        found = _layout_holding(sub, w)
        if found is not None:
            return found
    return None


# 確定＝藍底白字的主要按鈕，取消＝白底；都加大、加粗
TASK_OK_STYLE = ("QPushButton { background-color: #2f7fd6; color: white; font-weight: bold;"
                 " border: 1px solid #1f5fa8; border-radius: 4px; padding: 6px 22px; }"
                 "QPushButton:hover { background-color: #4793e6; }"
                 "QPushButton:pressed { background-color: #2367b5; }")
TASK_CANCEL_STYLE = ("QPushButton { background-color: #ffffff; color: #222; font-weight: bold;"
                     " border: 1px solid #8f9aa8; border-radius: 4px; padding: 6px 22px; }"
                     "QPushButton:hover { background-color: #e8f0fa; border-color: #4f87cc; }"
                     "QPushButton:pressed { background-color: #d3e3f6; }")


def _style_task_buttons(ctrl):
    for box in ctrl.findChildren(QtGui.QDialogButtonBox):
        for b in box.buttons():
            role = box.buttonRole(b)
            primary = role in (QtGui.QDialogButtonBox.AcceptRole, QtGui.QDialogButtonBox.YesRole,
                               QtGui.QDialogButtonBox.ApplyRole)
            b.setStyleSheet(TASK_OK_STYLE if primary else TASK_CANCEL_STYLE)
            b.setMinimumHeight(34)
            b.setMinimumWidth(96)


def _task_scroll(lay):
    for i in range(lay.count()):
        w = lay.itemAt(i).widget()
        if isinstance(w, QtGui.QScrollArea):
            return w
    return None


def fit_task_buttons(ctrl):
    """內容區只佔需要的高度，確定／取消緊接在內容下面；內容太長時才用捲軸，按鈕留在底部。"""
    try:
        parent = ctrl.parentWidget()
        lay = _layout_holding(parent.layout() if parent else None, ctrl)
        scroll = _task_scroll(lay) if lay is not None else None
        if scroll is None or scroll.widget() is None:
            return
        need = scroll.widget().sizeHint().height() + 2 * scroll.frameWidth() + 2
        avail = parent.height() - ctrl.sizeHint().height() - 16
        h = max(80, min(need, avail))
        if scroll.maximumHeight() != h or scroll.minimumHeight() != h:
            scroll.setMinimumHeight(h)     # 固定成剛好的高度，下面的空白才不會分走空間
            scroll.setMaximumHeight(h)
    except RuntimeError:
        pass


def move_task_buttons_down(ctrl):
    try:
        parent = ctrl.parentWidget()
        lay = _layout_holding(parent.layout() if parent else None, ctrl)
        if lay is None:
            return
        if not ctrl.property("inv_moved"):
            ctrl.setProperty("inv_moved", True)
            lay.removeWidget(ctrl)
            lay.addWidget(ctrl)
            lay.addStretch(1)          # 多出來的空間放在按鈕下面
            _style_task_buttons(ctrl)
        fit_task_buttons(ctrl)
    except RuntimeError:
        pass             # 面板已經關掉


def _task_buttons_shown(w):
    if TASK_BUTTONS_AT_BOTTOM and w.metaObject().className() == "Gui::TaskView::TaskEditControl":
        QtCore.QTimer.singleShot(0, lambda w=w: move_task_buttons_down(w))


def _task_content_changed(w):
    """任務面板內容變高／變矮（展開、收合、加了邊線）或面板改變大小時，重新貼齊按鈕。"""
    if not TASK_BUTTONS_AT_BOTTOM:
        return
    cn = w.metaObject().className()
    if cn not in ("QSint::ActionPanel", "Gui::TaskView::TaskPanel"):
        return
    p = w
    while p is not None and p.metaObject().className() != "Gui::TaskView::TaskPanel":
        p = p.parentWidget()
    if p is None:
        return
    for c in p.findChildren(QtGui.QWidget):
        if c.metaObject().className() == "Gui::TaskView::TaskEditControl" and c.property("inv_moved"):
            QtCore.QTimer.singleShot(0, lambda c=c: fit_task_buttons(c))


class _ContextMenuNamer(QtCore.QObject):
    """右鍵選單是每次按右鍵時才產生的：在它顯示的那一刻把名稱換掉。"""
    def eventFilter(self, obj, ev):
        try:
            if ev.type() == QtCore.QEvent.Show and isinstance(obj, QtGui.QMenu):
                walk_menu(obj)
                add_finish_to_menu(obj)
                add_new_sketch_to_menu(obj)
            elif ev.type() == QtCore.QEvent.Show and isinstance(obj, QtGui.QDialog):
                if not redundant_dim_to_reference(obj):
                    circle_dim_to_center(obj)
            elif ev.type() == QtCore.QEvent.Hide and isinstance(obj, QtGui.QDialog):
                dim_dialog_hidden(obj)
            elif ev.type() == QtCore.QEvent.Show and isinstance(obj, QtGui.QWidget):
                _task_buttons_shown(obj)
            elif ev.type() in (QtCore.QEvent.LayoutRequest, QtCore.QEvent.Resize) and isinstance(obj, QtGui.QWidget):
                _task_content_changed(obj)
        except Exception as e:
            try:
                App.Console.PrintError("MyLayoutPanel：%s\n" % e)
            except Exception:
                pass
        return False


def install_context_namer():
    remove_context_namer()
    if not USE_MY_NAMES and not FINISH_SKETCH_IN_MENU:
        return
    App._MyLayoutCtxNamer = _ContextMenuNamer()   # 也負責在草圖右鍵選單加「完成草圖」
    QtGui.QApplication.instance().installEventFilter(App._MyLayoutCtxNamer)


def remove_context_namer():
    f = getattr(App, "_MyLayoutCtxNamer", None)
    if f is not None:
        try:
            QtGui.QApplication.instance().removeEventFilter(f)
        except Exception:
            pass
        App._MyLayoutCtxNamer = None


def _rgb_uint(c):
    return (c[0] << 24) | (c[1] << 16) | (c[2] << 8)


def apply_background():
    """3D 畫面背景改成淺藍漸層（寫進 FreeCAD 偏好設定，開著的視窗會馬上跟著變）。"""
    if not MY_BACKGROUND:
        return
    p = App.ParamGet("User parameter:BaseApp/Preferences/View")
    top, bottom = _rgb_uint(BG_TOP), _rgb_uint(BG_BOTTOM)
    if (p.GetBool("Gradient", False) and not p.GetBool("Simple", False)
            and p.GetUnsigned("BackgroundColor2", 0) == top
            and p.GetUnsigned("BackgroundColor3", 0) == bottom
            and not p.GetBool("RadialGradient", False)
            and not p.GetBool("UseBackgroundColorMid", False)):
        return
    p.SetBool("Simple", False)
    p.SetBool("RadialGradient", False)
    p.SetBool("UseBackgroundColorMid", False)
    p.SetUnsigned("BackgroundColor2", top)
    p.SetUnsigned("BackgroundColor3", bottom)
    p.SetBool("Gradient", True)


# 淺色背景時，草圖線條改成深色才看得清楚（原本是給深色背景用的白色）
SKETCH_COLORS_LIGHT_BG = {
    "EditedEdgeColor": 0x202020FF,       # 編輯中的草圖線
    "SketchEdgeColor": 0x202020FF,       # 草圖線
    "SketchVertexColor": 0x202020FF,     # 草圖端點
    "CreateLineColor": 0x202020FF,       # 正在畫的線
    "CursorCrosshairColor": 0x202020FF,  # 十字游標
    "CursorTextColor": 0x1F3F8FFF,       # 游標旁的文字
    "FullyConstrainedColor": 0x2F8F2FFF, # 完全拘束後的線（深綠）
}


def apply_part_color():
    """新零件的預設顏色（寫進 FreeCAD 偏好設定）；已經做好的零件顏色不會變。"""
    if not MY_PART_COLOR:
        return
    p = App.ParamGet("User parameter:BaseApp/Preferences/View")
    want = {"DefaultShapeColor": _rgb_uint(PART_COLOR) | 0xFF,
            "DefaultShapeLineColor": _rgb_uint(PART_EDGE_COLOR) | 0xFF}
    for k, v in want.items():
        if p.GetUnsigned(k, 0) != v:
            p.SetUnsigned(k, v)
    if p.GetInt("DefaultShapeShininess", 90) != PART_SHININESS:
        p.SetInt("DefaultShapeShininess", PART_SHININESS)
    if p.GetBool("RandomColor", False):
        p.SetBool("RandomColor", False)


def apply_sketch_colors():
    if not MY_BACKGROUND:
        return
    p = App.ParamGet("User parameter:BaseApp/Preferences/View")
    for k, v in SKETCH_COLORS_LIGHT_BG.items():
        if p.GetUnsigned(k, 0) != v:
            p.SetUnsigned(k, v)


def apply_sketch_habits():
    if not MY_SKETCH_HABITS:
        return
    p = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Sketcher")
    want = {
        "ContinuousCreationMode": True,        # 畫完一個圖形，工具繼續（按 Esc 或右鍵才結束）
        "ContinuousConstraintMode": True,      # 標完一個尺寸，尺寸工具繼續
        "ShowDialogOnDistanceConstraint": True,  # 標尺寸後馬上跳出輸入框
        "LeaveSketchWithEscape": False,        # Esc 只結束目前工具，不會離開草圖
    }
    for k, v in want.items():
        if p.GetBool(k, not v) != v:
            p.SetBool(k, v)


def apply_mouse():
    if not MY_MOUSE:
        return
    style = "Gui::RevitNavigationStyle"   # 中鍵平移、滾輪縮放、Shift＋中鍵旋轉
    if MIDDLE_DRAG_ROTATE:
        style = "Gui::SolidWorksNavigationStyle"   # 中鍵拖曳旋轉
    p = App.ParamGet("User parameter:BaseApp/Preferences/View")
    if p.GetString("NavigationStyle", "") != style:
        p.SetString("NavigationStyle", style)
    if not p.GetBool("ZoomAtCursor", False):
        p.SetBool("ZoomAtCursor", True)
    if MY_ORBIT:
        if p.GetInt("OrbitStyle", -1) != 1:
            p.SetInt("OrbitStyle", 1)          # 1 = 軌跡球（自由旋轉）
        if p.GetInt("RotationMode", -1) != 1:
            p.SetInt("RotationMode", 1)        # 1 = 繞滑鼠按下的點旋轉
        if p.GetBool("ShowRotationCenter", True):
            p.SetBool("ShowRotationCenter", False)
    # 已經開著的視窗也換過去
    try:
        for doc in App.listDocuments().values():
            gd = Gui.getDocument(doc.Name)
            for v in gd.mdiViewsOfType("Gui::View3DInventor"):
                if v.getNavigationType() != style:
                    v.setNavigationType(style)
    except Exception:
        pass


# ---- F2 平移 / F3 縮放 / F4 旋轉----
# 按住功能鍵時，把左鍵拖曳換成對應的中鍵動作送給 3D 畫面
_FKEYS = {QtCore.Qt.Key_F2: "pan", QtCore.Qt.Key_F3: "zoom", QtCore.Qt.Key_F4: "orbit"}


def _is_3d_view(w):
    for _ in range(5):
        if w is None:
            return False
        if w.metaObject().className() in ("Gui::View3DInventor", "Gui::View3DInventorViewer"):
            return True
        w = w.parent()
    return False


def _nav_camera():
    try:
        from pivy import coin    # noqa: F401  先載入 pivy，否則拿不到相機
        return Gui.ActiveDocument.ActiveView.getCameraNode()
    except Exception:
        return None


def _cam_frame(cam):
    from pivy import coin
    rot = cam.orientation.getValue()
    pos = cam.position.getValue()
    fd = cam.focalDistance.getValue()
    d = rot.multVec(coin.SbVec3f(0, 0, -1))
    return coin, rot, pos, fd, d


def _orbit_depth(w):
    """旋轉中心：畫面正中央的零件表面；正中央沒有零件時，用整個模型中心的深度。"""
    try:
        v = Gui.ActiveDocument.ActiveView
        coin, rot, pos, fd, d = _cam_frame(_nav_camera())
        r = w.devicePixelRatio()
        info = v.getObjectInfo((int(w.width() * r / 2), int(w.height() * r / 2)))
        if info:
            c = coin.SbVec3f(info["x"], info["y"], info["z"])
        else:
            box = App.BoundBox()
            for o in Gui.ActiveDocument.Document.Objects:
                if o.isDerivedFrom("Part::Feature") and o.ViewObject.Visibility:
                    b = o.Shape.BoundBox
                    if b.isValid() and b.DiagonalLength < 1e9:
                        m = o.getGlobalPlacement().multiply(o.Placement.inverse()).toMatrix()
                        box.add(b.transformed(m))
            if not box.isValid():
                return None
            c = coin.SbVec3f(box.Center.x, box.Center.y, box.Center.z)
        return (c - pos).dot(d)
    except Exception:
        return None


def _cam_orbit(dx, dy, depth=None):
    """以畫面中心為圓心旋轉：滑鼠往哪拖，模型就往哪轉"""
    cam = _nav_camera()
    if cam is None:
        return
    coin, rot, pos, fd, d = _cam_frame(cam)
    if depth is not None:
        fd = depth
    focal = pos + d * fd
    k = math.radians(0.45)
    local = coin.SbRotation(coin.SbVec3f(0, 1, 0), -dx * k) * coin.SbRotation(coin.SbVec3f(1, 0, 0), -dy * k)
    new = local * rot
    nd = new.multVec(coin.SbVec3f(0, 0, -1))
    cam.orientation.setValue(new)
    cam.position.setValue(focal - nd * fd)


def _cam_roll(da):
    """繞著視線方向轉（在圓圈外面拖曳）"""
    cam = _nav_camera()
    if cam is None:
        return
    coin, rot, pos, fd, d = _cam_frame(cam)
    cam.orientation.setValue(coin.SbRotation(coin.SbVec3f(0, 0, 1), da) * rot)


class _OrbitRing(QtGui.QWidget):
    """旋轉圓圈：按住 F4 時畫在 3D 畫面中央"""
    def __init__(self, parent):
        QtGui.QWidget.__init__(self, parent)
        self.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents, True)
        self.setAttribute(QtCore.Qt.WA_NoSystemBackground, True)
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground, True)
        self.setGeometry(parent.rect())

    def geom(self):
        w, h = self.parent().width(), self.parent().height()
        return w / 2.0, h / 2.0, 0.36 * min(w, h)

    def paintEvent(self, e):
        cx, cy, r = self.geom()
        pt = QtGui.QPainter(self)
        pt.setRenderHint(QtGui.QPainter.Antialiasing, True)
        pen = QtGui.QPen(QtGui.QColor(40, 70, 120, 200))
        pen.setWidthF(1.6)
        pt.setPen(pen)
        pt.setBrush(QtCore.Qt.NoBrush)
        pt.drawEllipse(QtCore.QPointF(cx, cy), r, r)
        pt.setBrush(QtGui.QColor(235, 240, 248, 230))
        for hx, hy in ((cx - r, cy), (cx + r, cy), (cx, cy - r), (cx, cy + r)):
            pt.drawEllipse(QtCore.QPointF(hx, hy), 6, 6)
        pt.drawLine(QtCore.QPointF(cx - 5, cy), QtCore.QPointF(cx + 5, cy))
        pt.drawLine(QtCore.QPointF(cx, cy - 5), QtCore.QPointF(cx, cy + 5))
        pt.end()


def _gl_under_cursor():
    w = QtGui.QApplication.widgetAt(QtGui.QCursor.pos())
    return w if w is not None and _is_3d_view(w) else None


def _cam_pan(dx, dy, vh):
    cam = _nav_camera()
    if cam is None or vh <= 0:
        return
    coin, rot, pos, fd, d = _cam_frame(cam)
    if cam.isOfType(coin.SoOrthographicCamera.getClassTypeId()):
        u = cam.height.getValue() / vh
    else:
        u = 2 * fd * math.tan(cam.heightAngle.getValue() / 2) / vh
    right = rot.multVec(coin.SbVec3f(1, 0, 0))
    up = rot.multVec(coin.SbVec3f(0, 1, 0))
    cam.position.setValue(pos - right * (dx * u) + up * (dy * u))


class _FKeyNav(QtCore.QObject):
    """按住 F2/F3/F4 時，左鍵拖曳直接移動相機（不送假的滑鼠事件，避免 FreeCAD 當掉）"""
    def __init__(self):
        QtCore.QObject.__init__(self)
        self.held = set()
        self.mode = None       # 左鍵按下時決定的動作，放開左鍵才結束
        self.last = None
        self.acc = 0.0
        self.vh = 0
        self.ring = None
        self.sub = None        # 旋轉方式：free / yaw / pitch / roll
        self.lp = None         # 左鍵平移：None / "maybe"（剛按下）/ "pan"（拖曳中）
        self.lp_start = None
        self.tool = None       # 工具列按下的 動態觀察／平移／縮放（"orbit"/"pan"/"zoom"），Esc 結束
        self.btn = QtCore.Qt.LeftButton
        self.depth = None
        self.start = None

    def set_tool(self, tool):
        self.tool = tool
        self.mode = None
        self.hide_ring()
        if tool == "orbit":
            self.show_ring(_active_gl())
        sync_nav_actions()

    def sync_tool(self):
        """視窗切換、改變大小時，圓圈跟著目前的 3D 畫面。"""
        if self.tool is None:
            return
        w = _active_gl()
        if w is None:
            self.set_tool(None)
        elif self.tool == "orbit" and self.mode is None:
            try:
                ok = self.ring is not None and self.ring.parent() is w
                if ok and self.ring.size() != w.size():
                    self.ring.setGeometry(w.rect())
            except RuntimeError:       # 視窗已經關掉
                self.ring, ok = None, False
            if not ok:
                self.hide_ring()
                self.show_ring(w)

    def show_ring(self, w=None):
        if self.ring is not None:
            return
        w = w or _gl_under_cursor()
        if w is None:
            return
        self.ring = _OrbitRing(w)
        self.ring.show()
        self.ring.raise_()

    def hide_ring(self):
        if self.ring is not None:
            try:
                self.ring.hide()
                self.ring.deleteLater()
            except Exception:
                pass
            self.ring = None

    def eventFilter(self, obj, ev):
        try:
            t = ev.type()
            if t in (QtCore.QEvent.KeyPress, QtCore.QEvent.KeyRelease):
                k = ev.key()
                if self.tool is not None and k == QtCore.Qt.Key_Escape:
                    if t == QtCore.QEvent.KeyPress:
                        QtCore.QTimer.singleShot(0, lambda: self.set_tool(None))
                    return True
                if k in _FKEYS and not ev.isAutoRepeat():
                    if t == QtCore.QEvent.KeyPress:
                        self.held.add(k)
                        if k == QtCore.Qt.Key_F4:
                            self.show_ring()
                    else:
                        self.held.discard(k)
                        if k == QtCore.Qt.Key_F4 and self.mode != "orbit" and self.tool != "orbit":
                            self.hide_ring()
                return False
            if t == QtCore.QEvent.ApplicationDeactivate:
                self.held.clear()
                self.mode = None
                if self.tool != "orbit":
                    self.hide_ring()
                return False
            if t not in (QtCore.QEvent.MouseButtonPress, QtCore.QEvent.MouseMove,
                         QtCore.QEvent.MouseButtonRelease, QtCore.QEvent.MouseButtonDblClick):
                return False
            # Shift＋中鍵：以畫面中心旋轉
            shift_mid = (MY_ORBIT and not MIDDLE_DRAG_ROTATE and self.mode is None
                         and t in (QtCore.QEvent.MouseButtonPress, QtCore.QEvent.MouseButtonDblClick)
                         and ev.button() == QtCore.Qt.MiddleButton
                         and bool(ev.modifiers() & QtCore.Qt.ShiftModifier) and _is_3d_view(obj))
            if self.mode is None and not self.held and self.tool is None and not shift_mid:
                return self.left_pan(obj, ev, t) if LEFT_DRAG_PAN else False
            if t in (QtCore.QEvent.MouseButtonPress, QtCore.QEvent.MouseButtonDblClick):
                if self.mode is not None or not _is_3d_view(obj):
                    return False
                if ev.button() != QtCore.Qt.LeftButton and not shift_mid:
                    return False
                k = [x for x in (QtCore.Qt.Key_F4, QtCore.Qt.Key_F2, QtCore.Qt.Key_F3) if x in self.held]
                want = "orbit" if shift_mid else (_FKEYS[k[0]] if k else self.tool)
                if want is None:
                    return False
                self.last = QtGui.QCursor.pos()
                if not shift_mid and not k:
                    c = obj.mapFromGlobal(self.last)
                    if c.x() > obj.width() - 170 and c.y() < 170:
                        return False               # 右上角的視圖方塊照原本操作
                self.mode = want
                self.btn = ev.button()
                self.start = self.last
                if want == "orbit":
                    self.depth = _orbit_depth(obj)
                if self.mode == "orbit":
                    # 看按在圓圈的哪裡：左右小圓 = 只左右轉；上下小圓 = 只上下轉；圈外 = 繞視線轉；圈內 = 自由轉
                    w, h = obj.width(), obj.height()
                    cx, cy, r = w / 2.0, h / 2.0, 0.36 * min(w, h)
                    lp = obj.mapFromGlobal(self.last)
                    x, y = lp.x(), lp.y()
                    near = lambda hx, hy: math.hypot(x - hx, y - hy) <= 12
                    if shift_mid:
                        self.sub = "free"          # 沒有圓圈，一律自由旋轉
                    elif near(cx - r, cy) or near(cx + r, cy):
                        self.sub = "yaw"
                    elif near(cx, cy - r) or near(cx, cy + r):
                        self.sub = "pitch"
                    elif math.hypot(x - cx, y - cy) > r:
                        self.sub = "roll"
                    else:
                        self.sub = "free"
                    self.center = obj.mapToGlobal(QtCore.QPoint(int(cx), int(cy)))
                self.acc = 0.0
                self.vh = obj.height()
                return True
            if self.mode is None:
                return False
            if t == QtCore.QEvent.MouseMove:
                p = QtGui.QCursor.pos()
                dx, dy = p.x() - self.last.x(), p.y() - self.last.y()
                self.last = p
                if self.mode == "orbit":
                    if self.sub == "roll":
                        c = self.center
                        a0 = math.atan2(p.y() - dy - c.y(), p.x() - dx - c.x())
                        a1 = math.atan2(p.y() - c.y(), p.x() - c.x())
                        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
                        _cam_roll(da)
                    elif self.sub == "yaw":
                        _cam_orbit(dx, 0, self.depth)
                    elif self.sub == "pitch":
                        _cam_orbit(0, dy, self.depth)
                    else:
                        _cam_orbit(dx, dy, self.depth)
                elif self.mode == "pan":
                    _cam_pan(dx, dy, self.vh)
                else:
                    self.acc -= dy                     # 往上拖 = 放大
                    while abs(self.acc) >= 30:
                        v = Gui.ActiveDocument.ActiveView
                        v.zoomIn() if self.acc > 0 else v.zoomOut()
                        self.acc -= 30 if self.acc > 0 else -30
                return True
            if t == QtCore.QEvent.MouseButtonRelease:
                if ev.button() == self.btn:
                    p = QtGui.QCursor.pos()
                    if (self.mode == "orbit" and self.btn == QtCore.Qt.LeftButton
                            and math.hypot(p.x() - self.start.x(), p.y() - self.start.y()) < 4):
                        # 點一下（沒拖）：那個位置移到畫面中央，成為新的旋轉中心
                        _cam_pan(self.center.x() - p.x(), self.center.y() - p.y(), self.vh)
                    self.mode = None
                    if QtCore.Qt.Key_F4 not in self.held and self.tool != "orbit":
                        self.hide_ring()
                return True
        except Exception as e:
            self.mode = None
            App.Console.PrintError("F2/F3/F4 操作：%s\n" % e)
        return False


def _active_gl():
    """目前 3D 視窗裡實際畫圖的元件。"""
    try:
        area = mw.findChild(QtGui.QMdiArea)
        sub = area.currentSubWindow()     # FreeCAD 在背景時 activeSubWindow 是空的
        if sub is None or _active_3d() is None:
            return None
        for w in sub.findChildren(QtGui.QWidget):
            if w.inherits("QOpenGLWidget") and w.isVisible():
                return w
    except Exception:
        pass
    return None


NAV_TOOLS = (("Inv_Zoom", "zoom", "縮放", "縮放：左鍵上下拖曳（Esc 結束，或按住 F3）"),
             ("Inv_Pan", "pan", "平移", "平移：左鍵拖曳（Esc 結束，或按住 F2）"),
             ("Inv_Orbit", "orbit", "動態觀察",
              "動態觀察：左鍵拖曳旋轉（Esc 結束，或按住 F4）\n圈內 = 自由旋轉，圈外 = 平面旋轉，"
              "左右／上下小圓 = 只轉一個方向\n點一下 = 把那個位置移到中央"))


def _nav_tool_clicked(tool, on):
    f = getattr(App, "_MyLayoutFKeyNav", None)
    if f is not None:
        f.set_tool(tool if on else None)


def nav_actions():
    acts = getattr(App, "_MyLayoutNavActs", None)
    if acts is None:
        acts = {}
        for name, tool, text, tip in NAV_TOOLS:
            a = QtGui.QAction(text, mw)
            a.setObjectName(name)
            a.setCheckable(True)
            a.setToolTip(tip)
            if ICON_DIR:
                a.setIcon(QtGui.QIcon(os.path.join(ICON_DIR, name + ".svg")))
            a.triggered.connect(lambda on=False, tool=tool: App._MyLayoutNavClick(tool, on))
            acts[name] = a
        App._MyLayoutNavActs = acts
    App._MyLayoutNavClick = _nav_tool_clicked      # 重新載入外掛後改用新的函式
    return acts


def sync_nav_actions():
    f = getattr(App, "_MyLayoutFKeyNav", None)
    tool = getattr(f, "tool", None)
    has = _active_3d() is not None
    for name, t, _, _ in NAV_TOOLS:
        a = nav_actions()[name]
        a.setEnabled(has and f is not None)
        a.setChecked(t == tool)


def _can_left_pan():
    try:
        if sketch_in_edit():
            return False
        gd = Gui.ActiveDocument
        return gd is not None and gd.getInEdit() is None
    except Exception:
        return False


def _sel_snapshot():
    out = []
    try:
        for s in Gui.Selection.getSelectionEx("", 0):
            out.append((s.DocumentName, s.ObjectName, tuple(s.SubElementNames)))
    except Exception:
        pass
    return out


def _sel_restore(snap):
    try:
        if _sel_snapshot() == snap:
            return
        Gui.Selection.clearSelection()
        for d, o, subs in snap:
            if subs:
                for sub in subs:
                    Gui.Selection.addSelection(d, o, sub)
            else:
                Gui.Selection.addSelection(d, o)
    except Exception:
        pass


def _left_pan(self, obj, ev, t):
    """左鍵拖曳平移：按下時照常交給 FreeCAD（點一下 = 選取），拖超過 6 像素才開始平移"""
    L = QtCore.Qt.LeftButton
    if t == QtCore.QEvent.MouseButtonPress:
        if ev.button() != L or not _is_3d_view(obj):
            return False                       # 事件會往外層視窗傳，外層的不要動狀態
        self.lp = None
        if ev.modifiers() != QtCore.Qt.NoModifier:
            return False
        lp = obj.mapFromGlobal(QtGui.QCursor.pos())
        if lp.x() > obj.width() - 170 and lp.y() < 170:
            return False                       # 右上角的視圖方塊照原本操作
        if not _can_left_pan():
            return False
        self.lp = "maybe"
        self.lp_sel = _sel_snapshot()
        self.lp_start = QtGui.QCursor.pos()
        self.last = self.lp_start
        self.vh = obj.height()
        return False
    if self.lp is None:
        return False
    if t == QtCore.QEvent.MouseMove:
        p = QtGui.QCursor.pos()
        if self.lp == "maybe":
            if math.hypot(p.x() - self.lp_start.x(), p.y() - self.lp_start.y()) < 6:
                return False
            self.lp = "pan"
            _sel_restore(self.lp_sel)          # 按下時順便選到的東西取消，回到按下前的選取
        _cam_pan(p.x() - self.last.x(), p.y() - self.last.y(), self.vh)
        self.last = p
        return True
    if t == QtCore.QEvent.MouseButtonRelease and ev.button() == L:
        if self.lp == "pan":
            snap = self.lp_sel
            QtCore.QTimer.singleShot(0, lambda: _sel_restore(snap))   # 放開時 FreeCAD 會當成點選，事後恢復
        self.lp = None
        return False
    return False


_FKeyNav.left_pan = _left_pan


def install_fkey_nav():
    remove_fkey_nav()
    if not MY_FKEYS and not LEFT_DRAG_PAN:
        return
    App._MyLayoutFKeyNav = _FKeyNav()
    QtGui.QApplication.instance().installEventFilter(App._MyLayoutFKeyNav)


def remove_fkey_nav():
    f = getattr(App, "_MyLayoutFKeyNav", None)
    if f is not None:
        try:
            f.hide_ring()
        except Exception:
            pass
        try:
            QtGui.QApplication.instance().removeEventFilter(f)
        except Exception:
            pass
        App._MyLayoutFKeyNav = None


NAV_STYLE_NAMES = {"Blender", "CAD", "Gesture", "MayaGesture", "OpenCascade", "OpenInventor",
                   "OpenSCAD", "Revit", "Siemens NX", "SolidWorks", "TinkerCAD", "Touchpad", "Touchpad"}


def nav_style_buttons():
    """右下角狀態列上，切換滑鼠操作方式的那個按鈕。"""
    out = []
    for w in mw.statusBar().findChildren(QtGui.QWidget):
        if isinstance(w, (QtGui.QAbstractButton, QtGui.QLabel)):
            t = w.text().replace("&", "").strip()
            if t in NAV_STYLE_NAMES:
                out.append(w)
    return out


def notification_buttons():
    """右下角狀態列上的通知按鈕（顯示訊息數量的「0」）。"""
    return [w for w in mw.statusBar().findChildren(QtGui.QWidget)
            if w.objectName() == "notificationArea"
            or "NotificationArea" in w.metaObject().className()]


def sync_nav_style_button():
    hide = []
    if HIDE_NAV_STYLE_BUTTON:
        hide += nav_style_buttons()
    if HIDE_NOTIFICATION_BUTTON:
        hide += notification_buttons()
    for w in hide:
        if w.isVisible():
            w.hide()


def _new_part_with_sketch():
    """開新零件就直接畫草圖：建立本體，在 XY 平面開一張草圖並進入編輯。"""
    try:
        doc = App.ActiveDocument
        if doc is None or len(doc.Objects) > 0:
            return
        if Gui.activeWorkbench().name() != "PartDesignWorkbench":
            Gui.activateWorkbench("PartDesignWorkbench")
        doc.openTransaction("新零件")
        body = doc.addObject("PartDesign::Body", "Body")
        doc.recompute()
        try:
            Gui.ActiveDocument.ActiveView.setActiveObject("pdbody", body)
        except Exception:
            pass
        xy = [f for f in body.Origin.OriginFeatures if f.Role == "XY_Plane"][0]
        sk = body.newObject("Sketcher::SketchObject", "Sketch")
        sk.AttachmentSupport = (xy, [""])
        sk.MapMode = "FlatFace"
        doc.recompute()
        doc.commitTransaction()
        Gui.ActiveDocument.setEdit(sk.Name)
    except Exception as e:
        App.Console.PrintError("新零件自動開草圖失敗：%s\n" % e)


def install_new_part_hook():
    a = mw.findChild(QtGui.QAction, "Std_New")
    if a is None:
        return
    old = getattr(App, "_MyLayoutNewHook", None)
    if old is not None:
        try:
            a.triggered.disconnect(old)
        except Exception:
            pass
        App._MyLayoutNewHook = None
    if not AUTO_SKETCH_ON_NEW and not NEW_DOC_LABEL:
        return

    def _on_new(*args):
        QtCore.QTimer.singleShot(150, _label_new_doc)
        if AUTO_SKETCH_ON_NEW:
            QtCore.QTimer.singleShot(400, _new_part_with_sketch)
    a.triggered.connect(_on_new)
    App._MyLayoutNewHook = _on_new


def remove_new_part_hook():
    a = mw.findChild(QtGui.QAction, "Std_New")
    old = getattr(App, "_MyLayoutNewHook", None)
    if a is not None and old is not None:
        try:
            a.triggered.disconnect(old)
        except Exception:
            pass
    App._MyLayoutNewHook = None


# 所有指令對話框（任務面板）的用語。
# 「元件名稱|原文」只在那個欄位換（同一個字在不同對話框意思不同時用），「原文」則全部對話框都換。
TASK_TEXTS = {
    # ── 對話框標題 ──
    "墊體參數": "擠出", "凹槽參數": "擠出（切割）",
    "旋轉參數": "迴轉", "挖槽參數": "迴轉（切割）",
    "孔參數": "孔", "加成放樣參數": "斷面混成", "減成放樣參數": "斷面混成（切割）",
    "加成管件參數": "掃掠", "減成管件參數": "掃掠（切割）",
    "加成管件斷面方向": "掃掠方向", "減成管件斷面方向": "掃掠方向",
    "加成管件斷面轉換": "斷面縮放", "減成管件斷面轉換": "斷面縮放",
    "加成螺旋參數": "螺旋", "減成螺旋參數": "螺旋（切割）",
    "圓角參數": "圓角", "倒角參數": "倒角", "拔模參數": "面拔模", "厚度參數": "薄殼",
    "鏡射參數": "鏡射", "線性陣列參數": "矩形陣列", "極座標陣列參數": "環形陣列",
    "多重轉換參數": "多重陣列", "加成方塊參數": "方塊", "加成圓柱參數": "圓柱",
    "基準平面參數": "工作平面", "基準線參數": "工作軸", "基準點參數": "工作點",
    "草圖編輯": "2D 草圖", "Constraints": "拘束", "元件": "幾何元素",
    # ── 共用 ──
    "OK": "確定", "Cancel": "取消",
    "開始": "起點", "輪廓平面": "草圖平面", "參考": "從選取面", "挑選參考": "選取面",
    "單側": "單一方向", "雙側": "不對稱", "側 1": "方向 1", "側 2": "方向 2",
    "標註尺寸": "距離", "到最後位置": "全部", "完全貫穿": "全部",
    "到起始面": "到下一個", "向上至面": "到", "上升到形狀": "到形狀", "偏移至面": "偏移",
    "斜角": "錐度", "反轉": "反向", "依平面對稱": "對稱",
    "選取參考…": "選取邊或軸…", "草圖法線": "垂直於草圖",
    "垂直草圖軸": "草圖垂直軸", "水平草圖軸": "草圖水平軸",
    "基準 X 軸": "X 軸", "基準 Y 軸": "Y 軸", "基準 Z 軸": "Z 軸",
    "基準 XY 平面": "XY 平面", "基準 XZ 平面": "XZ 平面", "基準 YZ 平面": "YZ 平面",
    "操作": "輸出", "差集": "切割", "交集實體": "相交",
    "變更時重新計算": "變更時即時更新", "顯示預覽覆疊": "顯示透明預覽",
    "選擇": "選取", "使用所有邊": "所有邊",
    "轉換主體": "實體", "變換工具形狀": "個別特徵",
    "產生次數": "數量", "翻面": "翻轉", "附件": "附著", "依附模式": "附著方式",
    # ── 擠出 ──
    "labelStart|開始": "起點", "textLabel1|類型": "範圍", "textLabelMode|類型": "範圍",
    "labelLength|間距": "距離", "groupBox|方向": "方向設定",
    "checkBoxAlongDirection|沿著草圖法線的長度": "沿草圖法線量測距離",
    "labelEdge|方向/邊": "方向參考",
    # ── 孔 ──
    "輪廓與放置": "放置", "基礎輪廓類型": "放置方式", "挖孔": "孔",
    "頭部類型": "孔頭類型", "頭部直徑": "孔頭直徑", "頭部深度": "孔頭深度",
    "自訂頭部值": "自訂孔頭尺寸", "埋頭角": "錐坑角度", "鑽孔角度": "鑽頭點",
    "包含深度": "深度含鑽頭點", "深度類型": "終止方式", "切換方向": "反向",
    "錐": "錐形孔", "類別 (Class)": "等級", "右手 (&R)": "右旋 (&R)", "左手 (&L)": "左旋 (&L)",
    "自訂間隙": "自訂間隙值",
    # ── 斷面混成 / 掃掠 ──
    "groupprofile|輪廓": "斷面", "加入輪廓圖": "加入斷面", "刪除輪廓圖": "移除斷面",
    "checkBoxClosed|關閉": "封閉", "掃掠路徑": "路徑", "加上邊": "加入路徑邊", "移除邊": "移除路徑邊",
    "comboBoxTransition|變換": "過渡", "定向模式": "方向模式", "comboBoxMode|標準": "路徑",
    "變換模式": "縮放模式", "常數": "固定", "多重輪廓圖": "多重斷面",
    # ── 螺旋 ──
    "俯仰高度角": "節距與高度", "俯仰轉角": "節距與圈數", "高度轉角": "高度與圈數",
    "高度-轉圈數-增長": "高度、圈數與增長", "螺距": "節距", "圓錐角": "錐度",
    "徑向成長": "徑向增長", "左撇子": "左旋",
    # ── 倒角 / 面拔模 / 薄殼 ──
    "同等距離": "距離", "距離與角度": "距離和角度",
    "sizeLabel|尺寸": "距離", "size2Label|尺寸 2": "距離 2",
    "中性平面": "固定平面", "拉拔方向": "拔模方向", "反轉拔模方向": "反向", "確認選取": "選取面",
    "壁厚朝內": "向內",
    # ── 鏡射 / 陣列 ──
    "labelPlane|平面": "鏡射平面", "comboPlane|選取參考…": "選取平面…",
    "comboMode|範圍": "距離", "總角度": "角度", "排列形式": "陣列方式",
    # ── 方塊 / 圓柱 / 工作特徵 ──
    "textLabel2_2|間距": "長度", "textLabel2|間距": "長度",
    "連接偏移(無效-未連接其他物件)": "偏移", "依附偏移（在其局部座標系中）：": "偏移（局部座標）：",
    "未連接任何物件": "尚未附著",
    # ── 測量 ──
    "Reset": "重設", "結果": "量測結果",
    # ── 2D 草圖 ──
    "拘束不足：": "未完全拘束，",
    "拘束不足": "未完全拘束", "完全拘束": "完全拘束", "過度拘束：": "拘束過多：",
    "拘束衝突：": "拘束互相衝突：", "多餘拘束：": "多餘的拘束：", "部分多餘拘束：": "部分多餘的拘束：",
    "空白草圖": "空白草圖", "貼齊格線": "鎖點至格線", "貼齊至物件": "鎖點至幾何",
    "貼齊角度": "鎖點角度", "建構幾何": "構造幾何", "外部幾何": "投影幾何",
    # ---- 組合的對話框（接合類型下拉選單 FreeCAD 用位置判斷，改文字不影響功能）----
    "jointType|固定": "剛性接合", "jointType|旋轉": "旋轉接合", "jointType|圓柱形": "圓柱接合",
    "jointType|滑桿": "滑動接合", "jointType|球": "球形接合", "jointType|距離": "貼合拘束",
    "jointType|平行": "平行拘束", "jointType|垂直": "垂直拘束", "jointType|角度": "角度拘束",
    "jointType|螺絲": "螺旋運動", "jointType|齒輪": "齒輪運動", "jointType|皮帶": "皮帶運動",
    "isolateLabel2|隔離": "其他元件", "isolateType|Transparent": "半透明",
    "isolateType|Wireframe": "線架構", "isolateType|Hidden": "隱藏", "isolateType|Disabled": "正常顯示",
    "offset1Label|偏移值1": "偏移 1", "offset2Label|偏移值2": "偏移 2",
    "顯示高級偏移量": "顯示進階偏移", "groupBox_limits|限制": "限制範圍",
    "求解器訊息": "組合狀態", "剛性子組裝體": "剛性次組合", "找不到零件？": "找不到元件？",
    "只顯示零件": "只顯示零件檔",
    "次組件子件": "展開次組合", "零件子件": "展開零件內容", "只有零件": "只列零件",
    "groupBox_1|行": "欄位", "新增欄": "新增欄位",
    "零件為單一實體": "元件視為單一實體", "Select a part": "選取元件", "徑向爆炸": "放射狀分解",
    "新建組立": "新建組合", "啟用組立": "啟用組合", "插入組件": "放置元件", "新零件": "建立元件",
    "切換固定/接地": "接地", "固定/接地": "接地", "約束": "拘束",
    "固定接頭": "剛性接合", "旋轉接頭": "旋轉接合", "圓柱接頭": "圓柱接合", "滑動接頭": "滑動接合",
    "球面接頭": "球形接合", "距離接頭": "貼合拘束", "平行接頭": "平行拘束", "垂直接點": "垂直拘束",
    "角度接頭": "角度拘束", "爆炸視圖": "分解視圖", "物料清單": "材料表",
}
# 草圖狀態「16 自由度」→ 改成「還需 16 個尺寸／拘束」
DOF_RE = re.compile(r"(\d+)\s*自由度")
DOF_TEXT = "還需 %s 個尺寸／拘束"
# 這些下拉選單 FreeCAD 可能用文字比對，不改（孔的螺紋規格等）
TASK_COMBO_SKIP = {"BaseProfileType", "ThreadType", "ThreadSize", "HoleCutType",
                   "ThreadFit", "HoleType", "ThreadDepthType", "listOfModes"}


def _task_new(w, t):
    return TASK_TEXTS.get(w.objectName() + "|" + t) or TASK_TEXTS.get(t)


def apply_task_names():
    """所有對話框（任務面板）裡的文字換成我習慣的用語。只改顯示文字，不影響功能。"""
    if not USE_MY_NAMES or not Gui.Control.activeDialog():
        return
    d = task_dock()
    if d is None:
        return
    for w in d.findChildren(QtGui.QWidget):
        if isinstance(w, QtGui.QComboBox):
            if w.objectName() in TASK_COMBO_SKIP:
                continue
            for i in range(w.count()):
                new = _task_new(w, w.itemText(i))
                if new:
                    w.setItemText(i, new)
        elif isinstance(w, QtGui.QGroupBox):
            new = _task_new(w, w.title())
            if new:
                w.setTitle(new)
        elif isinstance(w, (QtGui.QLabel, QtGui.QAbstractButton)):
            t = w.text()
            if not t:
                continue
            # 文字可能前後有空白，或包在超連結 HTML 裡：只換掉文字本身，連結保留
            plain = re.sub(r"<[^>]+>", "", t).strip()
            new = _task_new(w, plain)
            if new is None and plain:
                m = DOF_RE.fullmatch(plain)
                if m:
                    new = DOF_TEXT % m.group(1)
            if new and new != plain:
                w.setText(t.replace(plain, new))

def _label_new_doc():
    """新文件改叫「零件1、零件2…」（存檔時的預設檔名也會跟著用這個）。"""
    if not NEW_DOC_LABEL:
        return
    doc = App.ActiveDocument
    if doc is None or doc.FileName or len(doc.Objects) > 1:
        return
    used = {d.Label for d in App.listDocuments().values() if d is not doc}
    n = 1
    while "%s%d" % (NEW_DOC_LABEL, n) in used:
        n += 1
    doc.Label = "%s%d" % (NEW_DOC_LABEL, n)


def apply_decimals():
    p = App.ParamGet("User parameter:BaseApp/Preferences/Units")
    if DECIMALS is not None and p.GetInt("Decimals", -1) != DECIMALS:
        p.SetInt("Decimals", DECIMALS)


# 新特徵在模型樹的名稱
FEATURE_LABELS = {
    "PartDesign::Body": "實體",
    "Sketcher::SketchObject": "草圖",
    "PartDesign::Pad": "擠出", "PartDesign::Pocket": "擠出",
    "PartDesign::Revolution": "迴轉", "PartDesign::Groove": "迴轉",
    "PartDesign::Hole": "孔",
    "PartDesign::Fillet": "圓角", "PartDesign::Chamfer": "倒角",
    "PartDesign::Draft": "面拔模", "PartDesign::Thickness": "薄殼",
    "PartDesign::AdditiveLoft": "斷面混成", "PartDesign::SubtractiveLoft": "斷面混成",
    "PartDesign::AdditivePipe": "掃掠", "PartDesign::SubtractivePipe": "掃掠",
    "PartDesign::AdditiveHelix": "螺旋", "PartDesign::SubtractiveHelix": "螺旋",
    "PartDesign::Mirrored": "鏡射",
    "PartDesign::LinearPattern": "矩形陣列", "PartDesign::PolarPattern": "環形陣列",
    "PartDesign::MultiTransform": "多重陣列",
    "PartDesign::Plane": "工作平面", "PartDesign::Line": "工作軸", "PartDesign::Point": "工作點",
    "PartDesign::AdditiveBox": "方塊", "PartDesign::SubtractiveBox": "方塊",
    "PartDesign::AdditiveCylinder": "圓柱", "PartDesign::SubtractiveCylinder": "圓柱",
    "PartDesign::AdditiveSphere": "球體", "PartDesign::SubtractiveSphere": "球體",
    "PartDesign::AdditiveCone": "圓錐", "PartDesign::SubtractiveCone": "圓錐",
    "PartDesign::AdditiveTorus": "環面", "PartDesign::SubtractiveTorus": "環面",
    "PartDesign::Boolean": "組合",
}


def _relabel(doc_name, obj_name):
    try:
        doc = App.getDocument(doc_name)
        o = doc.getObject(obj_name)
        if o is None or o.Label != o.Name:     # 使用者自己取過名字的不動
            return
        base = FEATURE_LABELS.get(o.TypeId)
        if not base:
            return
        used = {x.Label for x in doc.Objects}
        n = 1
        while "%s%d" % (base, n) in used:
            n += 1
        o.Label = "%s%d" % (base, n)
    except Exception:
        pass


class _MyLayoutDocObserver(object):
    """新建立的特徵改成我習慣的名稱；開舊檔時不動。"""
    def __init__(self):
        self.restoring = set()

    def slotStartRestoreDocument(self, doc):
        self.restoring.add(doc.Name)

    def slotFinishRestoreDocument(self, doc):
        self.restoring.discard(doc.Name)

    def slotCreatedObject(self, obj):
        try:
            doc = obj.Document
            if doc.Name in self.restoring or getattr(doc, "Restoring", False):
                return
            if obj.TypeId in FEATURE_LABELS:
                QtCore.QTimer.singleShot(0, lambda d=doc.Name, n=obj.Name: _relabel(d, n))
        except Exception:
            pass


class _MyLayoutGuiObserver(object):
    """完成草圖後轉成等角視圖。"""
    def slotResetEdit(self, vp):
        try:
            if ISO_AFTER_SKETCH and vp.Object.TypeId == "Sketcher::SketchObject":
                QtCore.QTimer.singleShot(150, _view_iso)
        except Exception:
            pass


def _view_iso():
    try:
        Gui.ActiveDocument.ActiveView.viewIsometric()
    except Exception:
        pass


def install_observers():
    remove_observers()
    if MY_FEATURE_LABELS:
        App._MyLayoutDocObs = _MyLayoutDocObserver()
        App.addDocumentObserver(App._MyLayoutDocObs)
    App._MyLayoutGuiObs = _MyLayoutGuiObserver()
    Gui.addDocumentObserver(App._MyLayoutGuiObs)


def remove_observers():
    o = getattr(App, "_MyLayoutDocObs", None)
    if o is not None:
        try:
            App.removeDocumentObserver(o)
        except Exception:
            pass
    App._MyLayoutDocObs = None
    o = getattr(App, "_MyLayoutGuiObs", None)
    if o is not None:
        try:
            Gui.removeDocumentObserver(o)
        except Exception:
            pass
    App._MyLayoutGuiObs = None


def sketch_in_edit():
    try:
        gd = Gui.ActiveDocument
        vp = gd.getInEdit() if gd else None
        return vp is not None and vp.Object.TypeId == "Sketcher::SketchObject"
    except Exception:
        return False


def _finish_sketch():
    try:
        Gui.runCommand("Sketcher_LeaveSketch", 0)
    except Exception:
        try:
            Gui.ActiveDocument.resetEdit()
        except Exception:
            pass


def _is_view_or_tree_menu():
    """右鍵選單是不是在 3D 畫面或模型樹上按出來的。"""
    w = QtGui.QApplication.widgetAt(QtGui.QCursor.pos())
    while w is not None:
        cn = w.metaObject().className()
        if "View3DInventor" in cn or "Quarter" in cn or isinstance(w, (QtGui.QGraphicsView, QtGui.QTreeWidget)):
            return True
        if isinstance(w, (QtGui.QMenu, QtGui.QMenuBar, QtGui.QToolBar)):
            return False
        w = w.parentWidget()
    return False


def add_finish_to_menu(menu):
    if not FINISH_SKETCH_IN_MENU or not sketch_in_edit():
        return
    if menu.property("inv_finish"):
        return
    if isinstance(menu.parent(), (QtGui.QMenu, QtGui.QMenuBar, QtGui.QToolButton)):
        return
    if not _is_view_or_tree_menu():
        return
    menu.setProperty("inv_finish", True)
    first = menu.actions()[0] if menu.actions() else None
    act = QtGui.QAction("完成草圖", menu)
    act.setIcon(_finish_icon())
    f = act.font()
    f.setBold(True)
    act.setFont(f)
    act.triggered.connect(lambda: QtCore.QTimer.singleShot(0, _finish_sketch))
    menu.insertAction(first, act)
    if first is not None:
        menu.insertSeparator(first)


# ---- 在平面上按右鍵 →「建立草圖」----
NEW_SKETCH_IN_MENU = True


def _planar_target():
    """找出右鍵要建草圖的平面：先看目前選取，沒有就看滑鼠下面（預選）的面。
    回傳 (文件名稱, 物件名稱, 子元素) 或 None。"""
    def ok(obj, sub):
        if obj is None:
            return False
        if not sub:     # 基準面、原點平面
            return obj.TypeId in ("App::Plane", "PartDesign::Plane")
        if not sub.startswith("Face"):
            return False
        try:
            f = obj.getSubObject(sub)
            if f is None:
                return False
            try:
                import Part
                if isinstance(f.Surface, Part.Plane):
                    return True
            except Exception:
                pass
            return f.findPlane() is not None
        except Exception:
            return False

    sel = Gui.Selection.getSelectionEx()
    if len(sel) == 1:
        s = sel[0]
        subs = list(s.SubElementNames)
        if len(subs) <= 1:
            sub = subs[0] if subs else ""
            return (s.DocumentName, s.ObjectName, sub) if ok(s.Object, sub) else None
        return None
    if sel:
        return None
    try:
        p = Gui.Selection.getPreselection()
        obj = p.Object
        subs = list(p.SubElementNames)
        sub = subs[0] if subs else ""
        if ok(obj, sub):
            return (p.DocumentName, p.ObjectName, sub)
    except Exception:
        pass
    return None


def _new_sketch_on(target):
    doc_name, obj_name, sub = target
    try:
        Gui.Selection.clearSelection()
        Gui.Selection.addSelection(doc_name, obj_name, sub)
        cmd = "PartDesign_NewSketch" if mw.findChild(QtGui.QAction, "PartDesign_NewSketch") else "Sketcher_NewSketch"
        Gui.runCommand(cmd, 0)
    except Exception as e:
        App.Console.PrintError("建立草圖：%s\n" % e)


def add_new_sketch_to_menu(menu):
    if not NEW_SKETCH_IN_MENU or sketch_in_edit():
        return
    if menu.property("inv_newsketch"):
        return
    if isinstance(menu.parent(), (QtGui.QMenu, QtGui.QMenuBar, QtGui.QToolButton)):
        return
    if not _is_view_or_tree_menu():
        return
    target = _planar_target()
    if target is None:
        return
    menu.setProperty("inv_newsketch", True)
    first = menu.actions()[0] if menu.actions() else None
    act = QtGui.QAction("建立草圖", menu)
    src = mw.findChild(QtGui.QAction, "PartDesign_NewSketch") or mw.findChild(QtGui.QAction, "Sketcher_NewSketch")
    if src is not None:
        act.setIcon(src.icon())
    f = act.font()
    f.setBold(True)
    act.setFont(f)
    # triggered 會多傳一個 checked（True/False），用 *_ 吃掉，不然會蓋掉 t
    act.triggered.connect(lambda *_, t=target: QtCore.QTimer.singleShot(0, lambda: _new_sketch_on(t)))
    menu.insertAction(first, act)
    if first is not None:
        menu.insertSeparator(first)


def _finish_icon():
    a = mw.findChild(QtGui.QAction, "Sketcher_LeaveSketch")
    if a is not None and not a.icon().isNull():
        return a.icon()
    return QtGui.QIcon()


def restore_names():
    for key, (t, tip, st, a) in list(App._MyLayoutOrigText.items()):
        try:
            a.setText(t)
            a.setToolTip(tip)
            a.setStatusTip(st)
        except Exception:
            pass
    App._MyLayoutOrigText.clear()


def apply_icons(tb):
    for a in tb.actions():
        if a.isSeparator():
            continue
        menu = a.menu()
        if menu is None:
            w = tb.widgetForAction(a)
            if isinstance(w, QtGui.QToolButton):
                menu = w.menu()
        subs = [m for m in menu.actions() if not m.isSeparator()] if menu is not None else []
        for m in subs:
            set_icon(m, icon_for(m))
            set_name(m)
        set_name(a, subs)
        if subs:
            # 下拉按鈕：顯示目前選到（勾選）的那一項的圖示
            cur = next((m for m in subs if m.isCheckable() and m.isChecked()), None)
            if cur is None and a.icon().cacheKey() in [m.icon().cacheKey() for m in subs]:
                continue     # 已經顯示某一項（已換好的）圖示，不動
            ic = icon_for(cur) if cur is not None else None
            if ic is None:
                ic = icon_for(a)
            set_icon(a, ic)
        else:
            set_icon(a, icon_for(a))


def restore_icons():
    for a, ic in list(App._MyLayoutOrigIcons.values()):
        try:
            a.setIcon(ic)
            a.setProperty("inv_icon", False)
        except Exception:
            pass
    App._MyLayoutOrigIcons.clear()


# 零件特徵的排列：第一組照我的使用順序，其他的放後面。
# 每個 [ ] 是一組，組和組之間有分隔線；沒列在這裡的指令照原本工具列的順序接在最後。
PANEL_LAYOUT = [
    ["PartDesign_Pad", "PartDesign_Revolution", "PartDesign_Hole", "PartDesign_Thickness",
     "PartDesign_AdditiveLoft", "PartDesign_AdditivePipe", "PartDesign_AdditiveHelix",
     "PartDesign_Fillet", "PartDesign_Chamfer", "PartDesign_Draft", "PartDesign_Boolean",
     "PartDesign_Defeaturing", "PartDesign_LinearPattern", "PartDesign_PolarPattern",
     "PartDesign_Mirrored"],
    ["PartDesign_CompSketches", "PartDesign_SubShapeBinder", "PartDesign_Clone",
     "Sketcher_ValidateSketch", "Part_CheckGeometry", "PartDesign_CompPrimitiveAdditive"],
    ["PartDesign_Pocket", "PartDesign_Groove", "PartDesign_SubtractiveLoft",
     "PartDesign_SubtractivePipe", "PartDesign_SubtractiveHelix",
     "PartDesign_CompPrimitiveSubtractive"],
    ["PartDesign_CircularPattern", "PartDesign_PathPattern", "PartDesign_PointPattern",
     "PartDesign_MultiTransform", "PartDesign_Body"],
]


def panel_groups(tbs):
    """回傳 [[(工具列, 指令), ...], ...]。有「擠出」的零件特徵畫面才套用 PANEL_LAYOUT。"""
    groups = [[(tb, a) for a in tb.actions() if not a.isSeparator() and a.isVisible()] for tb in tbs]
    found = {}
    for g in groups:
        for tb, a in g:
            found.setdefault(a.objectName(), (tb, a))
    if "PartDesign_Pad" not in found:
        return groups
    out, used = [], set()
    for names in PANEL_LAYOUT:
        names = [n for n in names if n in found]
        out.append([found[n] for n in names])
        used.update(names)
    return out + [[x for x in g if x[1].objectName() not in used] for g in groups]


def target_toolbars():
    out = []
    for tb in mw.findChildren(QtGui.QToolBar):
        if tb.parent() is not mw:
            continue
        n = tb.objectName().lower()
        if tb.objectName() in EXACT_NAMES or any(k.lower() in n for k in KEYWORDS):
            out.append(tb)
    return out


def tuck_away(tb):
    """把原工具列縮成 0 大小藏在上方；FreeCAD 仍可決定它顯示與否。"""
    if tb.property("inv_tucked"):
        return
    tb.setToolButtonStyle(QtCore.Qt.ToolButtonIconOnly)
    tb.setOrientation(QtCore.Qt.Horizontal)
    mw.addToolBar(QtCore.Qt.TopToolBarArea, tb)
    tb.setMovable(False)
    tb.setFixedSize(0, 0)
    tb.setProperty("inv_tucked", True)


def restore(tb):
    tb.setMinimumSize(0, 0)
    tb.setMaximumSize(16777215, 16777215)
    tb.setToolButtonStyle(QtCore.Qt.ToolButtonIconOnly)
    tb.setOrientation(QtCore.Qt.Horizontal)
    mw.addToolBar(QtCore.Qt.TopToolBarArea, tb)
    tb.setMovable(True)
    tb.setProperty("inv_tucked", False)


# ---- 畫質：反鋸齒、細緻曲面、補光 ----
HIGH_QUALITY = True            # False = 不改畫質設定
MESH_DEVIATION = 0.05          # 曲面精細度（%）：越小越圓滑，FreeCAD 預設 0.2
MESH_ANGLE = 8.0               # 圓弧每幾度切一段：越小越圓滑，FreeCAD 預設 28.5


def apply_quality():
    if not HIGH_QUALITY:
        return
    p = App.ParamGet("User parameter:BaseApp/Preferences/View")
    if p.GetInt("AntiAliasing", 0) != 4:
        p.SetInt("AntiAliasing", 4)            # 4 = MSAA 8x，新開的 3D 視窗才會生效
    for k in ("EnableFillLight", "EnableBacklight"):
        if not p.GetBool(k, False):
            p.SetBool(k, True)
    p = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Part")
    for k, v in (("MeshDeviation", MESH_DEVIATION), ("MeshAngularDeflection", MESH_ANGLE)):
        if abs(p.GetFloat(k, -1.0) - v) > 1e-6:
            p.SetFloat(k, v)                   # 之後新做的零件


# ---- 擬真：零件表面反射攝影棚燈光（像金屬），不畫黑邊線；只影響顯示，不改零件顏色 ----
REAL_NODE = "MyLayoutRealistic"


def _studio_image(n=256):
    def sm(a, b, x):
        x = max(0.0, min(1.0, (x - a) / (b - a)))
        return x * x * (3 - 2 * x)
    data = bytearray()
    for j in range(n):
        y = (j + 0.5) / n * 2 - 1
        base = 0.56 + 0.34 * sm(-0.6, 0.6, y) - 0.10 * (1 - sm(0.0, 0.2, abs(y + 0.12)))
        by = 1 - sm(0.10, 0.22, abs(y - 0.45))
        ry = 1 - sm(0.27, 0.58, abs(y - 0.1))
        for i in range(n):
            x = (i + 0.5) / n * 2 - 1
            v = base + 0.30 * by * (1 - sm(0.17, 0.36, abs(x + 0.35))) \
                + 0.16 * ry * (1 - sm(0.06, 0.13, abs(x - 0.5)))
            data.append(int(255 * max(0.0, min(1.0, v))))
    return n, bytes(data)


def _real_node(view, create=False):
    from pivy import coin
    sg = view.getSceneGraph()
    for i in range(sg.getNumChildren()):
        if sg.getChild(i).getName().getString() == REAL_NODE:
            return sg.getChild(i)
    if not create:
        return None
    n, data = _studio_image()
    tex = coin.SoTexture2()
    tex.image.setValue(coin.SbVec2s(n, n), 1, data)
    tex.model = coin.SoTexture2.MODULATE
    sw = coin.SoSwitch()
    sw.setName(REAL_NODE)
    sw.addChild(tex)
    sw.addChild(coin.SoTextureCoordinateEnvironment())
    sw.whichChild = coin.SO_SWITCH_ALL
    pos = 0
    for i in range(sg.getNumChildren()):
        if "Camera" in sg.getChild(i).getTypeId().getName().getString():
            pos = i + 1
    sg.insertChild(sw, pos)
    return sw


def _active_3d():
    try:
        v = Gui.ActiveDocument.ActiveView
        return v if hasattr(v, "getSceneGraph") else None
    except Exception:
        return None


def refine_document(doc):
    """把太粗的曲面改細緻（只改顯示精細度）。"""
    for o in doc.Objects:
        vo = getattr(o, "ViewObject", None)
        if vo is None or not hasattr(vo, "Deviation") or not hasattr(vo, "AngularDeflection"):
            continue
        if vo.Deviation > MESH_DEVIATION + 1e-6:
            vo.Deviation = MESH_DEVIATION
        if float(vo.AngularDeflection) > MESH_ANGLE + 1e-6:
            vo.AngularDeflection = MESH_ANGLE


def set_realistic(on):
    v = _active_3d()
    if v is None:
        return
    node = _real_node(v)
    if on:
        if HIGH_QUALITY:
            refine_document(Gui.ActiveDocument.Document)
        if node is None:
            _real_node(v, True)
        Gui.runCommand("Std_DrawStyle", 5)     # 描影（不畫邊線）
    else:
        if node is not None:
            v.getSceneGraph().removeChild(node)
        Gui.runCommand("Std_DrawStyle", 0)     # 回到預設樣式（有邊線）
    sync_realistic()


def _real_action():
    a = getattr(App, "_MyLayoutRealAct", None)
    if a is None:
        a = QtGui.QAction("擬真", mw)
        a.setObjectName("Inv_Realistic")
        a.setCheckable(True)
        a.setToolTip("擬真顯示：金屬反光、不畫邊線。再按一次回到有邊線的樣式")
        pm = QtGui.QPixmap(48, 48)
        pm.fill(QtCore.Qt.transparent)
        q = QtGui.QPainter(pm)
        q.setRenderHint(QtGui.QPainter.Antialiasing, True)
        gr = QtGui.QRadialGradient(17, 15, 34)
        for s, c in ((0, "#ffffff"), (0.3, "#c9d2dc"), (0.75, "#5d6875"), (1, "#2b2f36")):
            gr.setColorAt(s, QtGui.QColor(c))
        q.setBrush(gr)
        q.setPen(QtGui.QPen(QtGui.QColor("#2b2f36"), 2))
        q.drawEllipse(4, 4, 40, 40)
        q.end()
        a.setIcon(QtGui.QIcon(pm))
        App._MyLayoutRealAct = a
    old = getattr(App, "_MyLayoutRealSlot", None)
    if old is not set_realistic:
        if old is not None:
            a.triggered.disconnect(old)
        a.triggered.connect(set_realistic)
        App._MyLayoutRealSlot = set_realistic
    return a


def sync_realistic():
    """按鈕跟著目前的視窗；畫草圖或編輯特徵時先關掉反光，顏色才準。"""
    a = _real_action()
    v = _active_3d()
    node = _real_node(v) if v is not None else None
    a.setEnabled(v is not None)
    a.setChecked(node is not None)
    if node is not None:
        want = -1 if Gui.ActiveDocument.getInEdit() is not None else -3    # -1 = 不套用，-3 = 套用
        if node.whichChild.getValue() != want:
            node.whichChild = want


def remove_realistic():
    for d in App.listDocuments().values():
        try:
            for v in Gui.getDocument(d.Name).mdiViewsOfType("Gui::View3DInventor"):
                node = _real_node(v)
                if node is not None:
                    v.getSceneGraph().removeChild(node)
        except Exception:
            pass


# ---- 上方工具列：合併成一條，順序照我的習慣 ----
MY_TOP_BAR = True        # False = 用 FreeCAD 原本的幾條工具列
TOP_BAR_SOURCES = ("File", "Edit", "View", "Structure", "Help")   # 這幾條合併進來
# (指令, 按鈕旁的文字)；None = 分隔線。其他指令自動接在最後
TOP_LAYOUT = [
    ("Std_New", ""), ("Std_Open", ""), ("Std_Save", ""), None,
    ("Std_Undo", ""), ("Std_Redo", ""), None,
    ("Part_SelectFilter", "選取"), None,
    ("Sketcher_LeaveSketch", "返回"), None,
    ("PartDesign_CompSketches", "草圖"), ("Std_Refresh", ""), None,
    ("Std_ViewFitAll", ""), ("Std_ViewBoxZoom", ""), ("Inv_Zoom", ""), ("Inv_Pan", ""),
    ("Std_ViewFitSelection", ""), ("Inv_Orbit", ""), ("Std_AlignToSelection", ""),
    ("Std_ViewGroup", ""), None,
    ("Std_DrawStyle", ""), ("Inv_Realistic", "擬真"), ("Std_SetAppearance", ""), None,
]


def _action_key(a):
    """復原／重做在工具列上沒有指令名稱，用快速鍵認。"""
    n = a.objectName()
    if n:
        return n
    for key, std in (("Std_Undo", QtGui.QKeySequence.Undo), ("Std_Redo", QtGui.QKeySequence.Redo)):
        if a.shortcut() in QtGui.QKeySequence.keyBindings(std):
            return key
    return ""


def _top_items():
    """回傳 (照順序的 [None 或 (指令名, 動作, 選單, 文字)], 來源工具列)。"""
    found, order, sources = {"Inv_Realistic": ("Inv_Realistic", _real_action(), None)}, [], []
    for n, a in nav_actions().items():
        found[n] = (n, a, None)
    for tb in mw.findChildren(QtGui.QToolBar):
        if tb.parent() is not mw or tb.objectName() == "MyLayoutTopBar":
            continue
        mine = tb.objectName() in TOP_BAR_SOURCES
        if mine:
            sources.append(tb)
        for a in tb.actions():
            n = "" if a.isSeparator() else _action_key(a)
            if not n:
                continue
            src = tb.widgetForAction(a)
            menu = a.menu()
            if menu is None and isinstance(src, QtGui.QToolButton):
                menu = src.menu()
            if n not in found:
                found[n] = (n, a, menu)
            if mine:
                order.append((TOP_BAR_SOURCES.index(tb.objectName()), n))
    items, used = [], set()
    for e in TOP_LAYOUT:
        if e is None:
            if items and items[-1] is not None:
                items.append(None)
            continue
        n, label = e
        if n not in found:
            cmd = Gui.Command.get(n)
            acts = cmd.getAction() if cmd is not None else []
            if len(acts or []) != 1:
                continue
            found[n] = (n, acts[0], None)
        items.append(found[n] + (label,))
        used.add(n)
    for _, n in sorted(order, key=lambda x: x[0]):
        if n not in used:
            items.append(found[n] + ("",))
            used.add(n)
    return items, sources


def _keep_label(b, label):
    try:
        if b.text() != label:
            b.setText(label)
    except RuntimeError:
        pass


def _drop_top_slots():
    for a, slot in getattr(App, "_MyLayoutTopSlots", []):
        try:
            a.changed.disconnect(slot)
        except Exception:
            pass
    App._MyLayoutTopSlots = []


def sync_top_bar():
    if not MY_TOP_BAR:
        return
    items, sources = _top_items()
    if not sources:
        return
    bar = getattr(App, "_MyLayoutTopBar", None)
    sig = tuple(None if i is None else (i[0], id(i[1]), id(i[2])) for i in items)
    if bar is None:
        bar = QtGui.QToolBar("我的標準工具列", mw)
        bar.setObjectName("MyLayoutTopBar")
        bar.setIconSize(mw.iconSize())
        bar.setMovable(False)
        App._MyLayoutTopBar = bar
        App._MyLayoutTopSig = None
        wb = mw.findChild(QtGui.QToolBar, "Workbench")
        if wb is not None and mw.toolBarArea(wb) == QtCore.Qt.TopToolBarArea:
            mw.insertToolBar(wb, bar)
        else:
            mw.addToolBar(QtCore.Qt.TopToolBarArea, bar)
    if sig != App._MyLayoutTopSig:
        App._MyLayoutTopSig = sig
        _drop_top_slots()
        for a in list(bar.actions()):      # 只拿掉自己做的按鈕，指令本身不動
            bar.removeAction(a)
            a.deleteLater()
        for it in items:
            if it is None:
                bar.addSeparator()
                continue
            n, a, menu, label = it
            b = QtGui.QToolButton()
            b.setDefaultAction(a)
            b.setAutoRaise(True)
            b.setIconSize(bar.iconSize())
            if menu is not None:
                b.setMenu(menu)
                b.setPopupMode(QtGui.QToolButton.MenuButtonPopup)
            if label:
                b.setToolButtonStyle(QtCore.Qt.ToolButtonTextBesideIcon)
                b.setText(label)
                slot = (lambda b=b, s=label: QtCore.QTimer.singleShot(0, lambda: _keep_label(b, s)))
                a.changed.connect(slot)     # 指令狀態改變時 Qt 會把文字換回去，再改回來
                App._MyLayoutTopSlots.append((a, slot))
            bar.addWidget(b)
    if bar.isHidden():
        bar.show()
    for tb in sources:
        tuck_away(tb)


def remove_top_bar():
    bar = getattr(App, "_MyLayoutTopBar", None)
    if bar is None:
        return
    App._MyLayoutTopBar = None
    _drop_top_slots()
    try:
        bar.setObjectName("")
        bar.hide()
        mw.removeToolBar(bar)
        bar.deleteLater()
    except Exception:
        pass


# 繪圖工具按鈕底色：白底＋細邊框（圖示的白線已改成深色，白底才看得清楚）
# 能用、不能用的按鈕底色一樣，整排看起來才一致；能不能用只看圖示深淺
BUTTON_STYLE = """
#MyLayoutPanelButtons QToolButton,
#MyLayoutPanelButtons QToolButton:disabled {
    background-color: #ffffff;
    border: 1px solid #a9b4c2;
    border-radius: 3px;
}
#MyLayoutPanelButtons QToolButton:hover {
    background-color: #dceaf9;
    border: 1px solid #4f87cc;
}
#MyLayoutPanelButtons QToolButton:pressed,
#MyLayoutPanelButtons QToolButton:checked {
    background-color: #c3dbf5;
    border: 1px solid #3a73bb;
}
"""


# 不能用的按鈕：Qt 預設把圖示變成很淡的灰色，幾乎看不到。
# 改成保留原本顏色、只淡化一些（0 = 看不到，1 = 跟能用的一樣）
DISABLED_ICON_OPACITY = 0.65

# 圖示裡的白色／淺灰色細線改成深色，放在白底上才看得到
# 大面積的白色（例如紙張、方塊的填色）會保留，只換線條
DARKEN_LIGHT_LINES = True
LINE_COLOR = "#262626"
_darken_cache = {}


def _is_light(c):
    r, g, b = c.red(), c.green(), c.blue()
    return c.alpha() > 0 and min(r, g, b) > 185 and max(r, g, b) - min(r, g, b) < 35


def _darken_light_lines(icon, pm, st):
    """先用兩倍大的圖示判斷哪些是細線、換成深色，再縮回原尺寸（小圖線條太粗，分不出線和面）"""
    key = (icon.cacheKey(), pm.width(), pm.height(), st == QtGui.QIcon.On)
    hit = _darken_cache.get(key)
    if hit is not None:
        return hit
    big = icon.pixmap(QtCore.QSize(max(48, pm.width() * 2), max(48, pm.height() * 2)),
                      QtGui.QIcon.Normal, st)
    im = big.toImage().convertToFormat(QtGui.QImage.Format_ARGB32)
    w, h = im.width(), im.height()
    light = [[_is_light(im.pixelColor(x, y)) for x in range(w)] for y in range(h)]
    if sum(map(sum, light)) > 0.2 * w * h:
        _darken_cache[key] = pm  # 白色佔很大面積的圖示（紙張、視窗類）本來就看得到，不動
        return pm
    r = max(2, w // 14)          # 看周圍多大範圍，判斷是細線還是大面積
    out = QtGui.QImage(im)
    dark = QtGui.QColor(LINE_COLOR)
    for y in range(h):
        for x in range(w):
            if not light[y][x]:
                continue
            n = t = 0
            for yy in range(max(0, y - r), min(h, y + r + 1)):
                row = light[yy]
                for xx in range(max(0, x - r), min(w, x + r + 1)):
                    t += 1
                    n += row[xx]
            if n < 0.8 * t:      # 周圍大多不是白色 → 是線條，換深色
                d = QtGui.QColor(dark)
                d.setAlpha(im.pixelColor(x, y).alpha())
                out.setPixelColor(x, y, d)
    out = out.scaled(pm.width(), pm.height(), QtCore.Qt.KeepAspectRatio,
                     QtCore.Qt.SmoothTransformation)
    res = QtGui.QPixmap.fromImage(out)
    res.setDevicePixelRatio(pm.devicePixelRatio())
    if len(_darken_cache) > 400:
        _darken_cache.clear()
    _darken_cache[key] = res
    return res


def _visible_disabled_icon(icon, size):
    if icon is None or icon.isNull():
        return icon
    out = QtGui.QIcon()
    for st in (QtGui.QIcon.Off, QtGui.QIcon.On):
        pm = icon.pixmap(size, QtGui.QIcon.Normal, st)
        if pm.isNull():
            continue
        if DARKEN_LIGHT_LINES:
            pm = _darken_light_lines(icon, pm, st)
        out.addPixmap(pm, QtGui.QIcon.Normal, st)
        out.addPixmap(pm, QtGui.QIcon.Active, st)
        dim = QtGui.QPixmap(pm.size())
        dim.setDevicePixelRatio(pm.devicePixelRatio())
        dim.fill(QtCore.Qt.transparent)
        p = QtGui.QPainter(dim)
        p.setOpacity(DISABLED_ICON_OPACITY)
        p.drawPixmap(0, 0, pm)
        p.end()
        out.addPixmap(dim, QtGui.QIcon.Disabled, st)
    return out


def _sync_button_icon(b, a):
    try:
        b.setIcon(_visible_disabled_icon(a.icon(), b.iconSize()))
    except RuntimeError:
        pass     # 按鈕已經被刪掉（面板重建過）


# 下方面板（Python 主控台、報告檢視）開 FreeCAD 時的高度（像素）
# 縮矮之後，左側多出來的高度會給模型樹；繪圖工具面板維持剛好放得下按鈕的高度
BOTTOM_DOCK_HEIGHT = 105


def apply_bottom_height():
    docks = [d for d in mw.findChildren(QtGui.QDockWidget)
             if d.parent() is mw and d.isVisible() and not d.isFloating()
             and mw.dockWidgetArea(d) == QtCore.Qt.BottomDockWidgetArea]
    if docks:
        mw.resizeDocks(docks, [BOTTOM_DOCK_HEIGHT] * len(docks), QtCore.Qt.Vertical)


class MyLayoutPanel(QtCore.QObject):
    def __init__(self):
        QtCore.QObject.__init__(self)
        self.signature = None
        self.last_error = None
        self.dock = QtGui.QDockWidget(TITLE, mw)
        self.dock.setObjectName(NAME)
        self.dock.setFeatures(QtGui.QDockWidget.DockWidgetMovable |
                              QtGui.QDockWidget.DockWidgetFloatable)
        self.scroll = QtGui.QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QtGui.QFrame.NoFrame)
        # 畫草圖時最上面出現「完成草圖」大按鈕
        outer = QtGui.QWidget()
        ov = QtGui.QVBoxLayout(outer)
        ov.setContentsMargins(4, 4, 4, 0)
        ov.setSpacing(2)
        self.finish_btn = QtGui.QPushButton("  完成草圖")
        self.finish_btn.setIcon(_finish_icon())
        self.finish_btn.setIconSize(QtCore.QSize(ICON, ICON))
        self.finish_btn.setMinimumHeight(BTN + 4)
        self.finish_btn.setToolTip("完成草圖，回到零件\n（FreeCAD 原名：關閉草圖）")
        self.finish_btn.setStyleSheet("QPushButton { font-weight: bold; text-align: left; padding-left: 6px; }")
        self.finish_btn.clicked.connect(_finish_sketch)
        self.finish_btn.setVisible(False)
        ov.addWidget(self.finish_btn)
        ov.addWidget(self.scroll, 1)
        self.dock.setWidget(outer)
        self.place()
        QtCore.QTimer.singleShot(100, apply_bottom_height)   # 先縮下方主控台，之後 fit 再定繪圖工具高度
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.poll)
        self.timer.start(800)
        self.poll()

    def place(self):
        """面板放在左側最上面，其他左側面板（模型樹、屬性）依序排在下面。"""
        others = [d for d in mw.findChildren(QtGui.QDockWidget)
                  if d is not self.dock and d.parent() is mw and d.isVisible()
                  and not d.isFloating()
                  and mw.dockWidgetArea(d) == QtCore.Qt.LeftDockWidgetArea]
        others.sort(key=lambda d: d.geometry().y())
        mw.addDockWidget(QtCore.Qt.LeftDockWidgetArea, self.dock)
        prev = self.dock
        seen = set()
        for d in others:
            y = d.geometry().y()
            if y in seen:          # 同一組分頁裡的其他分頁，跳過
                continue
            seen.add(y)
            mw.splitDockWidget(prev, d, QtCore.Qt.Vertical)
            prev = d

    def poll(self):
        try:
            tbs = target_toolbars()
            for tb in tbs:
                tuck_away(tb)
                apply_icons(tb)
            for tb in mw.findChildren(QtGui.QToolBar):
                if tb.parent() is mw and tb.objectName() in TOP_NAMES:
                    apply_icons(tb)
            sync_top_bar()
            sync_realistic()
            f = getattr(App, "_MyLayoutFKeyNav", None)
            if hasattr(f, "sync_tool"):
                f.sync_tool()
            sync_nav_actions()
            sync_task_dock()
            sync_property_view()
            sync_nav_style_button()
            apply_menu_names()
            apply_task_names()
            remember_constraint_count()
            show_finish = FINISH_SKETCH_BUTTON and sketch_in_edit()
            if self.finish_btn.isVisible() != show_finish:
                self.finish_btn.setVisible(show_finish)
                QtCore.QTimer.singleShot(50, self.fit)
            sig = tuple((id(tb), tb.isHidden(), len(tb.actions())) for tb in tbs)
            if sig != self.signature:
                self.signature = sig
                self.rebuild([tb for tb in tbs if not tb.isHidden()])
        except Exception as e:
            msg = str(e)
            if msg != self.last_error:
                self.last_error = msg
                App.Console.PrintError("繪圖工具面板：%s\n" % msg)

    def rebuild(self, tbs):
        # 拆掉上一次建立按鈕時接上的圖示同步
        for a, slot in getattr(self, "icon_slots", []):
            try:
                a.changed.disconnect(slot)
            except Exception:
                pass
        self.icon_slots = []
        w = QtGui.QWidget()
        w.setObjectName("MyLayoutPanelButtons")
        w.setStyleSheet(BUTTON_STYLE)
        v = QtGui.QVBoxLayout(w)
        v.setContentsMargins(4, 4, 4, 4)
        v.setSpacing(4)
        groups = panel_groups(tbs)
        first = True
        for pairs in groups:
            acts = [a for _, a in pairs]
            if not acts:
                continue
            if not first:
                line = QtGui.QFrame()
                line.setFrameShape(QtGui.QFrame.HLine)
                line.setFrameShadow(QtGui.QFrame.Sunken)
                v.addWidget(line)
            first = False
            grid = QtGui.QGridLayout()
            grid.setSpacing(2)
            grid.setContentsMargins(0, 0, 0, 0)
            for i, a in enumerate(acts):
                b = QtGui.QToolButton()
                b.setDefaultAction(a)
                b.setAutoRaise(True)
                b.setToolButtonStyle(QtCore.Qt.ToolButtonIconOnly)
                b.setIconSize(QtCore.QSize(ICON, ICON))
                b.setFixedSize(BTN, BTN)
                # 不能用時圖示保留顏色；按鈕狀態或圖示改變時重新套用
                _sync_button_icon(b, a)
                slot = (lambda b=b, a=a: _sync_button_icon(b, a))
                a.changed.connect(slot)
                self.icon_slots.append((a, slot))
                src = pairs[i][0].widgetForAction(a)
                menu = a.menu()
                if menu is None and isinstance(src, QtGui.QToolButton):
                    menu = src.menu()
                if menu is not None:
                    # 有下拉選單的按鈕：大小跟其他按鈕一樣，右下角有小三角形
                    # 點一下 = 執行目前的項目；按住不放或按右鍵 = 開選單
                    b.setMenu(menu)
                    b.setPopupMode(QtGui.QToolButton.DelayedPopup)
                    b.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
                    b.customContextMenuRequested.connect(lambda pos, btn=b: btn.showMenu())
                    b.setStyleSheet("QToolButton::menu-indicator { subcontrol-position: right bottom;"
                                    " subcontrol-origin: padding; width: 7px; height: 7px; }")
                grid.addWidget(b, i // COLS, i % COLS, QtCore.Qt.AlignLeft | QtCore.Qt.AlignTop)
            for c in range(COLS):
                grid.setColumnMinimumWidth(c, BTN)
                grid.setColumnStretch(c, 0)
            row = QtGui.QHBoxLayout()
            row.addLayout(grid)
            row.addStretch(1)
            v.addLayout(row)
        v.addStretch(1)
        self.scroll.setWidget(w)
        QtCore.QTimer.singleShot(150, self.fit)
        QtCore.QTimer.singleShot(1500, self.fit)   # 剛開 FreeCAD 時版面還在變，再調一次

    def fit(self):
        try:
            self._fit()
        except RuntimeError:
            pass     # 重新載入面板時，舊面板已刪除，略過

    def _fit(self):
        w = self.scroll.widget()
        if w is None:
            return
        # 高度：剛好放得下全部按鈕；太高時最多佔視窗 55%，多的用捲軸
        # 標題列、「完成草圖」按鈕、邊距的高度用實際量的（＝面板高度－按鈕區可見高度）
        content_h = w.sizeHint().height()
        overhead = max(self.dock.height() - self.scroll.viewport().height(), 30)
        full_h = content_h + overhead + 2
        max_h = int(mw.height() * 0.55)
        need_h = min(full_h, max_h)
        # 寬度：剛好貼合按鈕（需要捲軸時再加上捲軸的寬度）
        # 先調高度，再看實際有沒有出現直捲軸（左側跟模型樹共用，實際高度可能比預估矮）
        # 跟下面的面板（模型樹）一起調，只調自己的話 Qt 常常不理
        below = [d for d in mw.findChildren(QtGui.QDockWidget)
                 if d is not self.dock and d.parent() is mw and d.isVisible()
                 and not d.isFloating()
                 and mw.dockWidgetArea(d) == QtCore.Qt.LeftDockWidgetArea
                 and d.geometry().y() > self.dock.geometry().y()]
        if below:
            nxt = min(below, key=lambda d: d.geometry().y())
            total = self.dock.height() + nxt.height()
            mw.resizeDocks([self.dock, nxt], [need_h, max(total - need_h, 80)], QtCore.Qt.Vertical)
        else:
            mw.resizeDocks([self.dock], [need_h], QtCore.Qt.Vertical)
        vsb = self.scroll.verticalScrollBar()
        sb = max(self.scroll.style().pixelMetric(QtGui.QStyle.PM_ScrollBarExtent),
                 vsb.sizeHint().width())
        need_w = w.sizeHint().width() + 8
        if full_h > max_h or self.dock.height() < full_h:
            need_w += sb
        mw.resizeDocks([self.dock], [need_w], QtCore.Qt.Horizontal)


# 先拿掉之前建立的面板（重複執行時）
# ---- 備份：第一次套用前，先記下會被改到的偏好設定，移除模板時才能還原 ----
BACKUP_FILE = "MyLayoutPanel_backup.json"      # 放在 FreeCAD 使用者資料夾，不在 Mod 裡，更新模板時才不會被刪
BACKUP_KEYS = {
    "View": {
        "Bool": ["Simple", "RadialGradient", "UseBackgroundColorMid", "Gradient", "RandomColor",
                 "ZoomAtCursor", "ShowRotationCenter", "EnableFillLight", "EnableBacklight"],
        "Unsigned": ["BackgroundColor2", "BackgroundColor3", "DefaultShapeColor",
                     "DefaultShapeLineColor"] + list(SKETCH_COLORS_LIGHT_BG),
        "Int": ["DefaultShapeShininess", "OrbitStyle", "RotationMode", "AntiAliasing"],
        "String": ["NavigationStyle"],
    },
    "Mod/Sketcher": {"Bool": ["ContinuousCreationMode", "ContinuousConstraintMode",
                              "ShowDialogOnDistanceConstraint", "LeaveSketchWithEscape"]},
    "Units": {"Int": ["Decimals"]},
    "Mod/Part": {"Float": ["MeshDeviation", "MeshAngularDeflection"]},
    "MainWindow": {"String": ["MainWindowState"]},     # 工具列和面板的排法（這時存的還是上次關閉時的）
}


def backup_settings():
    """只在還沒有備份時做一次。value 是 None 代表原本沒設定過，還原時就把它刪掉。"""
    import os
    import json
    path = os.path.join(App.getUserAppDataDir(), BACKUP_FILE)
    if os.path.exists(path):
        return
    v = App.ParamGet("User parameter:BaseApp/Preferences/View")
    m = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Part")
    # 從沒有備份功能的舊版更新：現在的值已經是模板的，不能當成原本的設定
    old_version = (v.GetUnsigned("BackgroundColor2", 0) == _rgb_uint(BG_TOP)
                   and abs(m.GetFloat("MeshDeviation", -1.0) - MESH_DEVIATION) < 1e-6)
    out = []
    for group, kinds in BACKUP_KEYS.items():
        p = App.ParamGet("User parameter:BaseApp/Preferences/" + group)
        have = {c[1]: c[2] for c in (p.GetContents() or [])}
        for kind, keys in kinds.items():
            for k in keys:
                out.append({"group": group, "type": kind, "name": k,
                            "value": None if old_version else have.get(k)})
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    os.replace(tmp, path)


old = getattr(App, "_MyLayoutPanel", None)
if old is not None:
    try:
        old.timer.stop()
        mw.removeDockWidget(old.dock)
        old.dock.deleteLater()
    except Exception:
        pass
    App._MyLayoutPanel = None

remove_top_bar()
if RESET or not MY_TOP_BAR:
    for _tb in mw.findChildren(QtGui.QToolBar):
        if _tb.objectName() in TOP_BAR_SOURCES and _tb.property("inv_tucked"):
            restore(_tb)

if RESET:
    remove_realistic()
    restore_icons()
    remove_context_namer()
    remove_dim_watch()
    remove_fkey_nav()
    remove_new_part_hook()
    remove_observers()
    restore_names()
    if getattr(App, "_MyLayoutDofLabel", None) is not None:
        try:
            mw.statusBar().removeWidget(App._MyLayoutDofLabel)
            App._MyLayoutDofLabel.deleteLater()
        except Exception:
            pass
        App._MyLayoutDofLabel = None
    d = task_dock()
    if d is not None:
        d.setVisible(True)
    for w in property_views():
        w.show()
    for w in nav_style_buttons() + notification_buttons():
        w.show()
    for tb in target_toolbars():
        restore(tb)
    print("已還原：拿掉繪圖工具面板，工具列回到上方。")
else:
    App._MyLayoutPanel = MyLayoutPanel()
    install_context_namer()
    install_dim_watch()
    install_fkey_nav()
    try:
        backup_settings()             # 備份失敗就不會往下改設定
        apply_background()
        apply_sketch_colors()
        apply_part_color()
        apply_sketch_habits()
        apply_mouse()
        apply_quality()
        install_new_part_hook()
        apply_decimals()
        install_observers()
    except Exception as e:
        App.Console.PrintError("背景設定失敗：%s\n" % e)
    print("已建立按照我的繪圖習慣編排的繪圖工具面板。")
