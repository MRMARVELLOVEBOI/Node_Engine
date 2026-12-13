"Edit > Preferences > Node Graph dialog (Node Angle, Node Style, Node Color)."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
import copy
from typing import Callable
from typing import Dict
from typing import Optional
from PySide6.QtCore import Qt
from PySide6.QtCore import Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QCheckBox
from PySide6.QtWidgets import QColorDialog
from PySide6.QtWidgets import QComboBox
from PySide6.QtWidgets import QDialog
from PySide6.QtWidgets import QDialogButtonBox
from PySide6.QtWidgets import QDoubleSpinBox
from PySide6.QtWidgets import QFormLayout
from PySide6.QtWidgets import QGridLayout
from PySide6.QtWidgets import QGroupBox
from PySide6.QtWidgets import QHBoxLayout
from PySide6.QtWidgets import QLabel
from PySide6.QtWidgets import QListWidget
from PySide6.QtWidgets import QPushButton
from PySide6.QtWidgets import QScrollArea
from PySide6.QtWidgets import QSlider
from PySide6.QtWidgets import QTabWidget
from PySide6.QtWidgets import QVBoxLayout
from PySide6.QtWidgets import QWidget
from node_engine.core.preferences import DEFAULT_CATEGORY_COLORS
from node_engine.core.preferences import GraphPreferences
from node_engine.core.preferences import NODE_VISUAL_STYLES
from node_engine.core.preferences import WIRE_ANGLE_STYLES
from node_engine.core.preferences import WIRE_PRIORITY_MODES


class _ColorPickButton(QPushButton):
    "Compact hex color swatch button opening QColorDialog."

    color_changed = Signal(str)

    @_original(43)
    def __init__(
        self,
        hex_color: str,
        title: str = "Pick Color",
        parent: Optional[QWidget] = None,
    ) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(52)
    def set_hex(self, hex_color: str) -> None:
        raise NotImplementedError

    def _pick(self) -> None:
        chosen = QColorDialog.getColor(QColor(self._hex), self, self._title)
        if chosen.isValid():
            self.set_hex(chosen.name())
            self.color_changed.emit(self._hex)
            return None


class PreferencesDialog(QDialog):
    "Preferences dialog with Node Graph -> Node Angle, Node Style, Node Color tabs."

    preferences_changed = Signal(object)

    @_original(72)
    def __init__(
        self,
        prefs: GraphPreferences,
        on_live_apply: Optional[Callable[[GraphPreferences], None]] = None,
        parent: Optional[QWidget] = None,
    ) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    def _emit_live(self) -> None:
        if self._on_live_apply:
            self._on_live_apply(self.prefs)
        self.preferences_changed.emit(self.prefs)

    @_original(129)
    def _build_angle_tab(self) -> QWidget:
        raise NotImplementedError

    @_original(199)
    def _build_style_tab(self) -> QWidget:
        raise NotImplementedError

    @_original(241)
    def _build_color_tab(self) -> QWidget:
        raise NotImplementedError

    @_original(285)
    def _sync_widgets_from_prefs(self) -> None:
        raise NotImplementedError

    def _reset_defaults(self) -> None:
        self.prefs.reset_defaults()
        self._sync_widgets_from_prefs()
        self._emit_live()

    def _save_only(self) -> None:
        self.prefs.save()
        self._backup = copy.deepcopy(self.prefs.to_dict())
        self._emit_live()

    def _accept_and_save(self) -> None:
        self.prefs.save()
        self._emit_live()
        self.accept()

    def _cancel_restore(self) -> None:
        self.prefs.load_dict(self._backup)
        self._emit_live()
        self.reject()
