"Nuke Properties Bin: stacked node parameter cards with sliders, keyframes, expressions, and color pickers."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
from typing import Dict
from typing import List
from typing import Optional
from PySide6.QtCore import Qt
from PySide6.QtCore import Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QAbstractSpinBox
from PySide6.QtWidgets import QCheckBox
from PySide6.QtWidgets import QColorDialog
from PySide6.QtWidgets import QComboBox
from PySide6.QtWidgets import QDoubleSpinBox
from PySide6.QtWidgets import QFileDialog
from PySide6.QtWidgets import QFormLayout
from PySide6.QtWidgets import QFrame
from PySide6.QtWidgets import QHBoxLayout
from PySide6.QtWidgets import QInputDialog
from PySide6.QtWidgets import QLabel
from PySide6.QtWidgets import QLineEdit
from PySide6.QtWidgets import QPushButton
from PySide6.QtWidgets import QScrollArea
from PySide6.QtWidgets import QSlider as BaseSlider, QStyle, QStyleOptionSlider


class QSlider(BaseSlider):
    """Absolute track seeking with normal Qt knob signals and keyboard control."""

    def _seek(self, event):
        opt = QStyleOptionSlider()
        self.initStyleOption(opt)
        handle = self.style().subControlRect(
            QStyle.CC_Slider, opt, QStyle.SC_SliderHandle, self
        )
        span = max(1, self.width() - handle.width())
        pos = round(event.position().x() - handle.width() / 2)
        self.setSliderPosition(
            QStyle.sliderValueFromPosition(
                self.minimum(), self.maximum(), pos, span, opt.upsideDown
            )
        )

    def mousePressEvent(self, event):
        if self.orientation() == Qt.Horizontal and event.button() == Qt.LeftButton:
            self.setSliderDown(True)
            self._seek(event)
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.orientation() == Qt.Horizontal and self.isSliderDown():
            self._seek(event)
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if (
            self.orientation() == Qt.Horizontal
            and event.button() == Qt.LeftButton
            and self.isSliderDown()
        ):
            self._seek(event)
            self.setSliderDown(False)
            event.accept()
        else:
            super().mouseReleaseEvent(event)


from PySide6.QtWidgets import QSpinBox
from PySide6.QtWidgets import QVBoxLayout
from PySide6.QtWidgets import QWidget
from node_engine.core.graph import NodeGraph
from node_engine.core.knob import Knob
from node_engine.core.media_io import probe_media_info
from node_engine.core.node import Node


class NodePropertyCard(QFrame):
    "Collapsible Nuke-style property card for one Node."

    knob_changed = Signal()
    closed = Signal(str)
    render_requested = Signal(object)
    pick_color_requested = Signal(object, object)

    @_original(42)
    def __init__(
        self, node: Node, graph: NodeGraph, parent: Optional[QWidget] = None
    ) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    def _on_rename(self) -> None:
        new_name = self.name_edit.text().strip()
        if new_name:
            if new_name != self.node.name:
                final_name = self.graph.rename_node(self.node.name, new_name)
                self.name_edit.setText(final_name)
                self.knob_changed.emit()
                return None
            return None

    def _on_disable_toggled(self, checked: bool) -> None:
        self.node.set_val("disable", checked)
        self.knob_changed.emit()

    @_original(115)
    def _make_anim_btn(self, knob: Knob, channel: int = 0) -> QPushButton:
        raise NotImplementedError

    @_original(155)
    def _build_knob_widget(self, knob: Knob) -> QWidget:
        raise NotImplementedError


class PropertiesPanel(QWidget):
    "Nuke Properties Bin holding stacked NodePropertyCards."

    knob_changed = Signal()
    render_requested = Signal(object)
    pick_color_requested = Signal(object, object)

    @_original(469)
    def __init__(self, graph: NodeGraph, parent: Optional[QWidget] = None) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(497)
    def open_node(self, node: Node) -> None:
        raise NotImplementedError

    def clear_all(self) -> None:
        self.open_nodes.clear()
        self.rebuild()

    def _close_card(self, name: str) -> None:
        if name in self.open_nodes:
            self.open_nodes.remove(name)
            self.rebuild()
            return None

    @_original(514)
    def rebuild(self) -> None:
        raise NotImplementedError
