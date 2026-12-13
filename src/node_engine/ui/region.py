"""Viewer-only region evaluation. Never store partial images in graph caches."""

import math
import numpy as np
from PySide6.QtCore import QObject, QEvent, Qt, QRect
from PySide6.QtWidgets import QRubberBand

from ..core.image_buffer import ImageBuffer

LOCAL = {
    "Grade",
    "ColorCorrect",
    "Saturation",
    "Exposure",
    "Premult",
    "Unpremult",
    "Invert",
    "Clamp",
    "HueShift",
    "Blur",
}


def evaluate_region(g, node, ctx, region):
    if node.NODE_CLASS == "Viewer":
        node = (
            node.get_input(int(node.val("active_input", ctx.frame) or 1) - 1)
            or node.first_connected_input()
        )
    if node is None:
        return
    chain = []
    pad = 0
    while node.NODE_CLASS in LOCAL and node.get_input(0) and not node.is_disabled:
        if node.NODE_CLASS == "Blur":
            pad += min(
                127, max(1, math.ceil(node.val("size", ctx.frame) * ctx.proxy_scale))
            )
        chain.append(node)
        node = node.get_input(0)
    memo = {}
    src = g._eval_recursive(node, ctx, memo)[0]
    if src is None:
        return
    w, h = src.width, src.height
    x, y, r, b = [round(v * d) for v, d in zip(region, (w, h, w, h))]
    left, top = max(0, x - pad), max(0, y - pad)
    rect = np.s_[top : min(h, b + pad), left : min(w, r + pad)]

    def crop(buf):
        if buf is None:
            return None
        if (buf.width, buf.height) != (w, h):
            buf = buf.resized(w, h)
        return ImageBuffer(
            buf.data[rect].copy(),
            {k: c[rect].copy() for k, c in buf.channels.items()},
            buf.metadata.copy(),
        )

    buf = crop(src)
    for effect in reversed(chain):
        inputs = {
            i: crop(g._eval_recursive(up, ctx, memo)[0]) if up else None
            for i, up in effect.inputs.items()
            if i
        }
        inputs[0] = buf
        buf = effect.process(inputs, ctx)
        if buf is None:
            return
    result = ImageBuffer.zeros(w, h)
    result.metadata = buf.metadata.copy()
    box = np.s_[y - top : b - top, x - left : r - left]
    result.data[y:b, x:r] = buf.data[box]
    for k, c in buf.channels.items():
        channel = np.zeros((h, w) + c.shape[2:], dtype=c.dtype)
        channel[y:b, x:r] = c[box]
        result.channels[k] = channel
    return result


class RegionTool(QObject):
    def __init__(self, w):
        super().__init__(w)
        self.w = w
        self.canvas = w.viewer.canvas_2d
        self.start = None
        self.band = QRubberBand(QRubberBand.Rectangle, self.canvas)
        self.action = w.studio.menu.addAction("ROI")
        self.action.setToolTip(
            "Draw a Viewer region. Toggle off to see the whole frame."
        )
        self.action.setShortcut("Ctrl+Alt+R")
        self.action.setCheckable(True)
        self.action.toggled.connect(self.toggle)
        w.studio.bar.addAction(self.action)
        self.enabled = False
        self.canvas.installEventFilter(self)

    def toggle(self, on):
        self.enabled = on
        self.start = None
        self.band.hide()
        self.canvas.setCursor(Qt.CrossCursor if on else Qt.ArrowCursor)
        if on:
            self.w.timeline.stop_playback()
            self.w.statusBar().showMessage(
                "Drag a rectangle in the 2D Viewer. Escape clears ROI.", 6000
            )
        else:
            self.w.viewer.region = None
            self.w.viewer.refresh()

    def eventFilter(self, obj, e):
        if not self.enabled or e.type() not in (
            QEvent.KeyPress,
            QEvent.MouseButtonPress,
            QEvent.MouseMove,
            QEvent.MouseButtonRelease,
        ):
            return False
        if e.type() == QEvent.KeyPress and e.key() == Qt.Key_Escape:
            self.action.setChecked(False)
            return True
        if e.type() == QEvent.MouseButtonPress and e.button() == Qt.LeftButton:
            self.start = e.position()
            self.canvas.setFocus()
            self.band.setGeometry(QRect(self.start.toPoint(), self.start.toPoint()))
            self.band.show()
            return True
        if self.start is not None and e.type() in (
            QEvent.MouseMove,
            QEvent.MouseButtonRelease,
        ):
            self.band.setGeometry(
                QRect(self.start.toPoint(), e.position().toPoint()).normalized()
            )
            if e.type() == QEvent.MouseButtonRelease:
                self.band.hide()
                self.set_rect(self.start, e.position())
                self.start = None
            return True
        return False

    def set_rect(self, a, b):
        buf = self.canvas.buf_a
        if buf is None:
            return
        points = np.array([self.canvas._widget_to_image(pt) for pt in (a, b)])
        points = np.clip(points / [buf.width, buf.height], 0, 1)
        lo, hi = points.min(0), points.max(0)
        if min((hi - lo) * [buf.width, buf.height]) >= 2:
            self.w.viewer.region = tuple([*lo, *hi])
            self.w.viewer.refresh()
