"Nuke-faithful 2D + 3D Viewer with channels, f-stop gain/gamma, A/B wipe, Transform gizmo, Roto drawing, and pixel readout."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
import colorsys
import math
from typing import List
from typing import Optional
from typing import Tuple
import numpy as np
from PySide6.QtCore import QPointF
from PySide6.QtCore import QRectF
from PySide6.QtCore import Qt
from PySide6.QtCore import Signal
from PySide6.QtGui import QBrush
from PySide6.QtGui import QColor
from PySide6.QtGui import QImage
from PySide6.QtGui import QKeyEvent
from PySide6.QtGui import QMouseEvent
from PySide6.QtGui import QPainter
from PySide6.QtGui import QPen
from PySide6.QtGui import QPixmap
from PySide6.QtGui import QPolygonF
from PySide6.QtGui import QWheelEvent
from PySide6.QtWidgets import QComboBox
from PySide6.QtWidgets import QHBoxLayout
from PySide6.QtWidgets import QLabel
from PySide6.QtWidgets import QPushButton
from PySide6.QtWidgets import QSlider
from PySide6.QtWidgets import QVBoxLayout
from PySide6.QtWidgets import QWidget
from node_engine.core.graph import NodeGraph
from node_engine.core.image_buffer import ImageBuffer
from node_engine.core.node import Node
from node_engine.nodes.nodes_3d import Camera3DNode
from node_engine.nodes.nodes_3d import Light3DNode
from node_engine.nodes.nodes_3d import Scene3DData
from node_engine.nodes.nodes_3d import collect_scene_objects


class ViewerCanvas2D(QWidget):
    "Hardware-accelerated QPainter 2D canvas with A/B wipe, Transform gizmo, Roto editing, and pixel probe."

    pixel_hovered = Signal(int, int, tuple)
    knob_edited = Signal()
    channel_shortcut_pressed = Signal(str)
    color_picked = Signal(list)

    MIN_ZOOM = 0.05
    MAX_ZOOM = 20.0

    @property
    def zoom(self):
        return self._zoom

    @zoom.setter
    def zoom(self, value):
        # Clamp in source coordinates even when the playback buffer is smaller.
        ratio = getattr(self, "play_ratio", 1.0)
        self._zoom = min(self.MAX_ZOOM * ratio, max(self.MIN_ZOOM * ratio, value))

    @_original(45)
    def __init__(self, graph: NodeGraph, parent: Optional[QWidget] = None) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    def set_buffers(
        self, buf_a: Optional[ImageBuffer], buf_b: Optional[ImageBuffer] = None
    ) -> None:
        self.buf_a = buf_a
        self.buf_b = buf_b
        self._rebuild_pixmaps()
        if self._fit_pending:
            if self.buf_a is not None:
                if self.width() > 64:
                    if self.height() > 64:
                        self.fit_to_view()
                        self._fit_pending = False
        self.update()

    @_original(87)
    def resizeEvent(self, event) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(93)
    def _rebuild_pixmaps(self) -> None:
        raise NotImplementedError

    def _buf_to_pixmap(self, buf, gain):

        active = getattr(self, "active_node", None)
        viewer = (
            self.graph.get_viewer() if active and active.NODE_CLASS == "Roto" else None
        )
        editing = (
            viewer is not None
            and viewer.get_input(self.graph.active_viewer_input) is active
            and buf is self.buf_a
            and not active.is_disabled
        )
        # Keep the plate visible for the first stroke, without changing output alpha.
        empty = editing and not active.val("shapes", self.graph.current_frame)
        from ..core.video_preview import preview

        if (
            preview()
            and self.channel_mode in ("rgba", "rgb")
            and self.gamma == 1.0
            and gain == 1.0
        ):
            import cv2 as cv
            from ..core.image_buffer import linear_to_srgb

            if not hasattr(self, "_display_lut"):
                self._display_lut = (
                    np.rint(
                        linear_to_srgb((np.arange(256, dtype=np.float32) / 255) ** 2)
                        * 255
                    )
                    .clip(0, 255)
                    .astype(np.uint8)
                )
            # Square-root encoding keeps the preview LUT precise near black.
            image = cv.convertScaleAbs(cv.sqrt(cv.max(buf.data, 0.0)), alpha=255.0)
            rgba = cv.LUT(image, self._display_lut)
            h, w = rgba.shape[:2]
            if empty or self.channel_mode == "rgb":
                rgba[..., 3] = 255
            else:
                rgba[..., 3] = cv.convertScaleAbs(
                    cv.max(cv.extractChannel(buf.data, 3), 0.0), alpha=255.0
                )
            img = QImage(rgba.data, w, h, w * 4, QImage.Format_RGBA8888)
            if empty or self.channel_mode == "rgb":
                return QPixmap.fromImage(img)
            key = (w, h, self.checker_bg)
            if getattr(self, "_tile_key", None) != key:
                tile = np.zeros((h, w), np.uint8)
                if self.checker_bg:
                    tile[:] = np.where(
                        (np.arange(h)[:, None] // 16 + np.arange(w) // 16) % 2, 22, 34
                    )
                self._tile = QPixmap.fromImage(
                    QImage(tile.data, w, h, w, QImage.Format_Grayscale8).copy()
                )
                self._tile_key = key
            pix = self._tile.copy()
            painter = QPainter(pix)
            painter.drawImage(0, 0, img)
            painter.end()
            return pix
        data = buf.to_display_uint8(self.channel_mode, gain, self.gamma, True)
        h, w = data.shape[:2]
        rgb = np.ascontiguousarray(data[..., :3])
        if self.channel_mode.lower() == "rgba" and not empty:
            # Composite the display RGB over black or checkerboard using straight alpha.
            cols = np.arange(w) // 16
            for y in range(0, h, 128):
                sl = slice(y, min(y + 128, h))
                alpha = data[sl, :, 3:4].astype(np.float32) / 255.0
                result = (
                    rgb[sl].astype(np.float32)
                    if editing and active.val("premult", self.graph.current_frame)
                    else rgb[sl] * alpha
                )
                if self.checker_bg:
                    tile = (np.arange(y, sl.stop)[:, None] // 16 + cols) % 2
                    result += np.where(tile == 0, 34, 22)[..., None] * (1 - alpha)
                rgb[sl] = np.rint(result).astype(np.uint8)
        return QPixmap.fromImage(
            QImage(rgb.data, w, h, 3 * w, QImage.Format_RGB888).copy()
        )

    def set_display_params(
        self,
        channel: str,
        gain_stops: float,
        gamma: float,
        wipe: bool,
        checker_bg: bool = True,
    ) -> None:
        self.channel_mode = channel
        self.gain_stops = gain_stops
        self.gamma = gamma
        self.wipe_enabled = wipe
        self.checker_bg = checker_bg
        self._rebuild_pixmaps()
        self.update()

    @_original(123)
    def fit_to_view(self) -> None:
        raise NotImplementedError

    def reset_zoom_100(self) -> None:
        self.zoom = getattr(self, "play_ratio", 1.0)
        self.pan = QPointF(0.0, 0.0)
        self.update()

    @_original(138)
    def _image_rect(self) -> QRectF:
        raise NotImplementedError

    @_original(148)
    def _widget_to_image(self, pt: QPointF) -> Tuple[float, float]:
        raise NotImplementedError

    @_original(158)
    def _image_to_widget(self, ix: float, iy: float) -> QPointF:
        raise NotImplementedError

    @_original(168)
    def paintEvent(self, event) -> None:
        raise NotImplementedError

    @_original(208)
    def _paint_transform_gizmo(self, p: QPainter) -> None:
        raise NotImplementedError

    @_original(227)
    def _paint_roto_overlay(self, p: QPainter) -> None:
        raise NotImplementedError

    _original_overlay = _paint_roto_overlay

    def _roto_start(self):
        if (
            self.active_node is None
            or self.active_node.NODE_CLASS != "Roto"
            or len(self._roto_draft) < 3
        ):
            return None
        x, y = self._roto_draft[0]
        scale = self.graph.proxy_scale
        return self._image_to_widget(x * scale, (self.graph.format.height - y) * scale)

    def _paint_roto_overlay(self, p):
        if hasattr(self, "tools"):
            self.tools.paint(p)
            return
        self._original_overlay(p)
        start = self._roto_start()
        if start is not None:
            p.save()
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(QColor("#ffbe48"), 2))
            p.drawEllipse(start, 9, 9)
            p.restore()

    def wheelEvent(self, event: QWheelEvent) -> None:
        delta = event.angleDelta().y() or event.pixelDelta().y()
        if delta:
            self.zoom *= 1.15 if delta > 0 else 1 / 1.15
            self.update()
        event.accept()

    @_original(256)
    def mousePressEvent(self, event: QMouseEvent) -> None:
        raise NotImplementedError

    _press_canvas = mousePressEvent

    def mousePressEvent(self, event):
        start = self._roto_start()
        if (
            start is not None
            and event.button() == Qt.LeftButton
            and not self._picking_color
        ):
            delta = event.position() - start
            if delta.x() ** 2 + delta.y() ** 2 <= 100:
                self.graph.push_undo()
                self._commit_roto_draft()
                event.accept()
                return
        self._press_canvas(event)

    @_original(302)
    def _commit_roto_draft(self) -> None:
        raise NotImplementedError

    @_original(314)
    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        raise NotImplementedError

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        self._panning = False
        self._dragging_wipe = False
        self._dragging_gizmo = False
        self.setCursor(Qt.CursorShape.ArrowCursor)

    @_original(352)
    def keyPressEvent(self, event: QKeyEvent) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError


class ViewerViewport3D(QWidget):
    "Interactive 3D scene viewport showing grid, axes, Camera3D frustums, Lights, and 3D geometry."

    @_original(373)
    def __init__(self, graph: NodeGraph, parent: Optional[QWidget] = None) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(384)
    def _project(self, pts: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        raise NotImplementedError

    @_original(414)
    def paintEvent(self, event) -> None:
        raise NotImplementedError

    def mousePressEvent(self, event: QMouseEvent) -> None:
        self._dragging = True
        self._last_pos = event.position()

    @_original(498)
    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        raise NotImplementedError

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        self._dragging = False

    @_original(509)
    def wheelEvent(self, event: QWheelEvent) -> None:
        raise NotImplementedError


class ViewerWidget(QWidget):
    "Complete Nuke Viewer pane with toolbar, 2D/3D switcher, and pixel status bar."

    knob_edited = Signal()
    proxy_changed = Signal()

    @_original(520)
    def __init__(self, graph: NodeGraph, parent: Optional[QWidget] = None) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    def _on_input_changed(self, text: str) -> None:
        viewer = self.graph.get_viewer()
        if viewer is None:
            return None
        slot = max(1, min(9, int(text)))
        viewer.set_val("active_input", slot)
        self.graph.active_viewer_input = slot - 1
        self.refresh()

    @_original(632)
    def _on_gain_changed(self, v: int) -> None:
        raise NotImplementedError

    @_original(636)
    def _on_gamma_changed(self, v: int) -> None:
        raise NotImplementedError

    def _reset_lut(self) -> None:
        self.gain_slider.setValue(0)
        self.gamma_slider.setValue(100)

    @_original(644)
    def _on_proxy_changed(self, text: str) -> None:
        raise NotImplementedError

    def _toggle_3d(self, checked: bool) -> None:
        if checked:
            self.canvas_2d.hide()
            self.canvas_3d.show()
            self.canvas_3d.update()
            return None
        self.canvas_3d.hide()
        self.canvas_2d.show()
        self.canvas_2d.update()

    def _apply_display(self) -> None:
        self.canvas_2d.set_display_params(
            channel=self.channel_combo.currentText(),
            gain_stops=self.gain_slider.value() / 10.0,
            gamma=self.gamma_slider.value() / 100.0,
            wipe=self.btn_wipe.isChecked(),
            checker_bg=self.btn_checker.isChecked(),
        )

    @_original(668)
    def start_eyedropper(self, callback) -> None:
        "Enable one-shot color picking from the 2D Viewer canvas."
        raise NotImplementedError

    @_original(683)
    def _update_pixel_bar(self, x: int, y: int, rgba: tuple) -> None:
        raise NotImplementedError

    def set_active_node(self, node: Optional[Node]) -> None:
        previous = self.canvas_2d.active_node
        self.canvas_2d.active_node = node
        if previous is not node and any(
            x is not None and x.NODE_CLASS == "Roto" for x in (previous, node)
        ):
            self.canvas_2d._rebuild_pixmaps()
        if hasattr(self.canvas_2d, "tools"):
            self.canvas_2d.tools.activate(node)
        self.canvas_2d.update()

    @_original(695)
    def refresh(self) -> None:
        raise NotImplementedError

    _refresh_full = refresh
    region = None

    def refresh(self):
        region = self.region
        if not region or self.btn_3d.isChecked():
            return self._refresh_full()
        previous = getattr(self.graph, "viewer_region", None)
        self.graph.viewer_region = region
        try:
            return self._refresh_full()
        finally:
            self.graph.viewer_region = previous
