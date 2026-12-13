"Curve Editor and Dope Sheet panels for inspecting and editing animated knob curves."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
from typing import List
from typing import Optional
from typing import Tuple
from PySide6.QtCore import QPointF
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtGui import QPainter
from PySide6.QtGui import QPen
from PySide6.QtWidgets import QLabel
from PySide6.QtWidgets import QTabWidget
from PySide6.QtWidgets import QVBoxLayout
from PySide6.QtWidgets import QWidget
from node_engine.core.graph import NodeGraph

CURVE_COLORS = [*("#E05A5A", "#5AE07A", "#5A9AE0", "#E0B85A", "#C46AE0")]


class CurveCanvas(QWidget):
    "Draws animation curves for selected animated nodes."

    @_original(18)
    def __init__(self, graph: NodeGraph, parent: Optional[QWidget] = None) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(22)
    def paintEvent(self, event) -> None:
        raise NotImplementedError


class DopeSheetCanvas(QWidget):
    "Draws keyframe rows per animated knob across the frame range."

    @_original(104)
    def __init__(self, graph: NodeGraph, parent: Optional[QWidget] = None) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(108)
    def paintEvent(self, event) -> None:
        raise NotImplementedError


class CurveDopeWidget(QTabWidget):
    "Combined Curve Editor & Dope Sheet dockable tab widget."

    @_original(149)
    def __init__(self, graph: NodeGraph, parent: Optional[QWidget] = None) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    def refresh(self) -> None:
        self.curve.update()
        self.dope.update()
