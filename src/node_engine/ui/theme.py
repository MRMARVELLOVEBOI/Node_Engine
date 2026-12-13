"Authentic Foundry Nuke dark charcoal theme and custom category icons."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
import os
import sys
from PySide6.QtCore import QPointF
from PySide6.QtCore import QRectF
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtGui import QIcon
from PySide6.QtGui import QPainter
from PySide6.QtGui import QPainterPath
from PySide6.QtGui import QPen
from PySide6.QtGui import QPixmap
from PySide6.QtGui import QPolygonF

NUKE_ORANGE = "#F7931E"
UE_BLUE = "#0070E0"
UE_BLUE_LIGHT = "#388BFF"
NUKE_BG_DARK = "#121214"
NUKE_BG_PANEL = "#1B1C1F"
NUKE_BG_RAISED = "#26282C"
NUKE_BORDER = "#0B0B0D"
NUKE_BORDER_LIGHT = "#363940"
NUKE_TEXT = "#DCE0E6"
NUKE_TEXT_DIM = "#8A909A"
NUKE_QSS = "".join(
    [
        "\nQMainWindow, QDialog {\n    background-color: ",
        str(NUKE_BG_DARK),
        ";\n    color: ",
        str(NUKE_TEXT),
        ';\n    font-family: "Segoe UI", "Inter", sans-serif;\n    font-size: 11px;\n}\nQWidget {\n    background-color: ',
        str(NUKE_BG_PANEL),
        ";\n    color: ",
        str(NUKE_TEXT),
        ";\n}\nQMenuBar {\n    background-color: #101012;\n    color: ",
        str(NUKE_TEXT),
        ";\n    border-bottom: 1px solid ",
        str(NUKE_BORDER),
        ";\n    padding: 3px 4px;\n}\nQMenuBar::item {\n    padding: 4px 10px;\n    border-radius: 4px;\n    background: transparent;\n}\nQMenuBar::item:selected {\n    background-color: ",
        str(NUKE_BG_RAISED),
        ";\n    color: #FFFFFF;\n}\nQMenu {\n    background-color: #1C1D21;\n    color: ",
        str(NUKE_TEXT),
        ";\n    border: 1px solid ",
        str(NUKE_BORDER_LIGHT),
        ";\n    border-radius: 4px;\n    padding: 4px;\n}\nQMenu::item {\n    padding: 5px 24px 5px 14px;\n    border-radius: 3px;\n}\nQMenu::item:selected {\n    background-color: ",
        str(UE_BLUE),
        ";\n    color: #FFFFFF;\n}\nQMenu::separator {\n    height: 1px;\n    background: #2C2E34;\n    margin: 4px 6px;\n}\nQDockWidget {\n    titlebar-close-icon: none;\n    titlebar-normal-icon: none;\n    color: ",
        str(NUKE_TEXT),
        ";\n    font-weight: 600;\n}\nQDockWidget::title {\n    background-color: #151619;\n    padding: 5px 10px;\n    border-top: 2px solid #222429;\n    border-bottom: 1px solid ",
        str(NUKE_BORDER),
        ";\n    text-align: left;\n}\nQTabWidget::pane {\n    border: 1px solid ",
        str(NUKE_BORDER),
        ";\n    background-color: ",
        str(NUKE_BG_PANEL),
        ";\n    border-radius: 4px;\n}\nQTabBar::tab {\n    background-color: #141518;\n    color: ",
        str(NUKE_TEXT_DIM),
        ";\n    padding: 6px 14px;\n    border: 1px solid ",
        str(NUKE_BORDER),
        ";\n    border-bottom: none;\n    border-top-left-radius: 6px;\n    border-top-right-radius: 6px;\n    margin-right: 2px;\n}\nQTabBar::tab:selected {\n    background-color: #222428;\n    color: #FFFFFF;\n    border-top: 2px solid ",
        str(UE_BLUE_LIGHT),
        ";\n}\nQToolBar {\n    background-color: #16171A;\n    border: 1px solid ",
        str(NUKE_BORDER),
        ";\n    spacing: 4px;\n    padding: 3px 6px;\n}\nQToolButton {\n    background-color: transparent;\n    border: 1px solid transparent;\n    border-radius: 4px;\n    padding: 4px 6px;\n    color: ",
        str(NUKE_TEXT),
        ";\n}\nQToolButton:hover {\n    background-color: #2A2C32;\n    border: 1px solid ",
        str(NUKE_BORDER_LIGHT),
        ";\n}\nQToolButton:checked {\n    background-color: #1F3552;\n    border: 1px solid ",
        str(UE_BLUE_LIGHT),
        ";\n    color: #FFFFFF;\n}\nQPushButton {\n    background-color: #2C2E34;\n    color: ",
        str(NUKE_TEXT),
        ";\n    border: 1px solid #121316;\n    border-radius: 4px;\n    padding: 4px 10px;\n}\nQPushButton:hover {\n    background-color: #383B42;\n    border-color: #4A4E58;\n}\nQPushButton:pressed {\n    background-color: #1A1B1F;\n}\nQPushButton:checked {\n    background-color: ",
        str(UE_BLUE),
        ";\n    border-color: ",
        str(UE_BLUE_LIGHT),
        ";\n    color: #FFFFFF;\n    font-weight: 600;\n}\nQLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QPlainTextEdit, QTextEdit {\n    background-color: #0E0F12;\n    color: ",
        str(NUKE_TEXT),
        ";\n    border: 1px solid #2A2C32;\n    border-radius: 4px;\n    padding: 3px 6px;\n    selection-background-color: ",
        str(UE_BLUE),
        ";\n    selection-color: #FFFFFF;\n}\nQLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {\n    border: 1px solid ",
        str(UE_BLUE_LIGHT),
        ";\n}\nQComboBox::drop-down {\n    border: none;\n    width: 18px;\n}\nQGroupBox {\n    border: 1px solid #2A2C32;\n    border-radius: 5px;\n    margin-top: 8px;\n    padding-top: 8px;\n    font-weight: 600;\n}\nQGroupBox::title {\n    subcontrol-origin: margin;\n    left: 10px;\n    padding: 0 4px;\n    color: #B8C0CC;\n}\nQSlider::groove:horizontal {\n    height: 5px;\n    background: #0D0E10;\n    border: 1px solid #26282E;\n    border-radius: 2px;\n}\nQSlider::sub-page:horizontal {\n    background: ",
        str(UE_BLUE),
        ";\n    border-radius: 2px;\n}\nQSlider::handle:horizontal {\n    background: #C8D0DC;\n    border: 1px solid #0C0D0F;\n    width: 11px;\n    height: 13px;\n    margin: -5px 0;\n    border-radius: 3px;\n}\nQSlider::handle:horizontal:hover {\n    background: #FFFFFF;\n    border-color: ",
        str(UE_BLUE_LIGHT),
        ";\n}\nQScrollBar:vertical {\n    background: #141518;\n    width: 10px;\n}\nQScrollBar::handle:vertical {\n    background: #353840;\n    min-height: 20px;\n    border-radius: 4px;\n}\nQScrollBar:horizontal {\n    background: #141518;\n    height: 10px;\n}\nQScrollBar::handle:horizontal {\n    background: #353840;\n    min-width: 20px;\n    border-radius: 4px;\n}\nQStatusBar {\n    background-color: #101114;\n    color: #9AA2AE;\n    border-top: 1px solid ",
        str(NUKE_BORDER),
        ";\n}\n",
    ]
)


@_original(221)
def make_tool_icon(kind: str, color_hex: str = "#555555", size: int = 26) -> QIcon:
    "Create a crisp vector icon for Node Engine tool categories and UI buttons."
    raise NotImplementedError


def make_category_icon(category: str, color_hex: str, size: int = 24) -> QIcon:
    "Create a crisp Nuke-style vector icon for a node category."
    return make_tool_icon(category, color_hex=color_hex, size=size)


@_original(352)
def _resolve_asset_path(filename: str) -> str:
    "Resolve an asset file under `assets/` in dev mode or frozen PyInstaller bundle."
    raise NotImplementedError


def get_app_icon_path() -> str:
    "Resolve `assets/node_engine.png` in dev mode or frozen PyInstaller bundle."
    return _resolve_asset_path("node_engine.png")


def get_app_icon() -> QIcon:
    "Return the Node Engine application QIcon with multi-size Windows `.ico` support."
    ico_path = _resolve_asset_path("node_engine.ico")
    if os.path.isfile(ico_path):
        icon = QIcon(ico_path)
        if not icon.isNull():
            return icon
    p = get_app_icon_path()
    if os.path.isfile(p):
        return QIcon(p)
    return make_tool_icon("3d", "#0070E0", 64)


@_original(385)
def set_windows_app_id(app_id: str) -> None:
    "Set Windows AppUserModelID so the taskbar uses the app's own icon instead of Python's."
    raise NotImplementedError

NUKE_QSS += """
QMainWindow::separator { width: 10px; height: 10px; background: #30333a; }
QMainWindow::separator:hover { background: #287dcc; }
QSlider::groove:horizontal { height: 5px; border-radius: 2px; background: #101216; }
QSlider::sub-page:horizontal { background: #367ec1; border-radius: 2px; }
QSlider::handle:horizontal { width: 12px; margin: -5px 0; border-radius: 5px; background: #c7d5e6; }
QSlider::handle:horizontal:hover, QSlider::handle:horizontal:pressed { background: #ffad43; }
"""
