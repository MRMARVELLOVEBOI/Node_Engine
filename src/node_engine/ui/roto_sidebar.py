"""Vector tool icons and direct manipulation of Roto geometry."""

import numpy as np
from PySide6.QtCore import Qt, QPointF, QRectF, QSize
from PySide6.QtGui import (
    QPainter,
    QPixmap,
    QIcon,
    QPen,
    QColor,
    QPainterPath,
    QPolygonF,
    QActionGroup,
)
from PySide6.QtWidgets import QHBoxLayout, QToolBar, QComboBox, QLabel


def icon(name):
    img = QPixmap(48, 48)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(2, 2)
    white = QColor("#e0eaf2")
    cyan = QColor("#55e5ca")
    p.setPen(QPen(white, 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))

    def line(*xy):
        p.drawPolyline(QPolygonF([QPointF(*q) for q in xy]))

    def dots(*xy):
        p.setPen(Qt.NoPen)
        p.setBrush(cyan)
        for x, y in xy:
            p.drawRect(QRectF(x - 1.6, y - 1.6, 3.2, 3.2))

    if name == "Edit":
        p.setBrush(white)
        p.drawPolygon(
            QPolygonF(
                [QPointF(x, y) for x, y in [(4, 3), (20, 13), (13, 14), (10, 21)]]
            )
        )
    elif name == "Transform":
        p.drawRect(5, 5, 14, 14)
        dots((5, 5), (5, 19), (19, 5), (19, 19))
    elif name == "Bézier":
        q = QPainterPath(QPointF(3, 18))
        q.cubicTo(8, 18, 9, 5, 21, 5)
        p.drawPath(q)
        p.drawLine(5, 8, 18, 15)
        dots((3, 18), (21, 5), (5, 8), (18, 15))
    elif name == "Cusped Bézier":
        line((3, 17), (10, 5), (20, 16))
        dots((3, 17), (10, 5), (20, 16))
    elif name == "B-spline":
        q = QPainterPath(QPointF(3, 16))
        q.cubicTo(4, -6, 20, 31, 21, 7)
        p.drawPath(q)
        dots((3, 16), (12, 12), (21, 7))
    elif name == "Ellipse":
        p.drawEllipse(3, 5, 18, 14)
    elif name == "Rectangle":
        p.drawRoundedRect(QRectF(3, 5, 18, 14), 5, 5)
    elif name == "Cusped Rectangle":
        p.drawRect(3, 5, 18, 14)
    elif name == "Freehand":
        line((3, 21), (5, 15), (17, 3), (21, 7), (9, 19), (3, 21))
        p.drawLine(14, 6, 18, 10)
    elif name == "Finish":
        p.setPen(QPen(cyan, 2.4))
        line((3, 12), (9, 18), (21, 5))
    elif name == "Cancel":
        p.drawLine(5, 5, 19, 19)
        p.drawLine(5, 19, 19, 5)
    else:
        p.setPen(QPen(QColor("#ff9289"), 1.7))
        line((6, 8), (7, 21), (17, 21), (18, 8))
        p.drawLine(4, 5, 20, 5)
        p.drawLine(10, 2, 14, 2)
        p.drawLine(10, 10, 10, 17)
        p.drawLine(14, 10, 14, 17)
    p.end()
    return QIcon(img)


def sidebar(self, viewer, tools):
    bar = self.bar = QToolBar("Roto tools", viewer)
    bar.setOrientation(Qt.Vertical)
    bar.setIconSize(QSize(21, 21))
    bar.setStyleSheet(
        "QToolBar{background:#171d24;spacing:2px;padding:4px;border-right:1px solid #35404a} QToolButton{border:1px solid transparent;border-radius:4px;padding:4px} QToolButton:hover{background:#314253;} QToolButton:checked{background:#105551;border:1px solid #39cbb5;}"
    )
    self.menu = QComboBox(viewer)
    self.menu.hide()
    self.menu.addItems(tools)
    self.info = QLabel(viewer)
    self.info.hide()
    group = QActionGroup(bar)
    self.buttons = {}
    for name in ["Edit", "Transform", *tools[:7]]:
        if name == "Bézier":
            bar.addSeparator()
        a = bar.addAction(icon(name), name)
        group.addAction(a)
        a.setCheckable(True)
        a.triggered.connect(lambda checked=False, k=name: self.menu.setCurrentText(k))
        self.buttons[name] = a

    def changed(*_):
        self.cancel()
        self.buttons[self.tool].setChecked(True)
        self.bar.setToolTip(self.info.text())
        self.c.setFocus()

    self.menu.currentIndexChanged.connect(changed)
    self.buttons[self.tool].setChecked(True)
    self.buttons["Transform"].setToolTip(
        "Transform • drag to move, drag handles to resize or rotate"
    )
    self.buttons["Edit"].setToolTip(
        "Edit points • Alt-drag tangent • Ctrl-click removes point"
    )
    bar.addSeparator()
    for name, slot in [
        ("Finish", self.finish),
        ("Cancel", self.cancel),
        ("Delete shape", self.delete),
    ]:
        bar.addAction(icon(name), name, lambda checked=False, fn=slot: fn())
    layout = viewer.layout()
    i = layout.indexOf(self.c)
    layout.removeWidget(self.c)
    row = QHBoxLayout()
    row.setSpacing(0)
    row.addWidget(bar)
    row.addWidget(self.c, 1)
    layout.insertLayout(i, row, 1)
    bar.hide()


class TransformTools:
    def bounds(self, shape):
        from ..nodes.curves import path

        arr = path(shape, self.c.graph.current_frame)
        lo, hi = arr.min(0), arr.max(0)
        mid = (lo + hi) / 2
        a, b = self.screen(lo), self.screen(hi)
        rect = QRectF(a, b).normalized()
        controls = [
            rect.topLeft(),
            rect.topRight(),
            rect.bottomLeft(),
            rect.bottomRight(),
            QPointF(rect.center().x(), rect.top()),
            QPointF(rect.center().x(), rect.bottom()),
            QPointF(rect.left(), rect.center().y()),
            QPointF(rect.right(), rect.center().y()),
            QPointF(rect.center().x(), rect.top() - 24),
        ]
        return rect, controls, mid

    def draw_bounds(self, p, shape):
        rect, pts, _ = self.bounds(shape)
        p.save()
        p.setPen(QPen(QColor("#ffcd65"), 1.2, Qt.DashLine))
        p.setBrush(Qt.NoBrush)
        p.drawRect(rect)
        p.setPen(QPen(QColor("#ffcd65"), 1.5))
        p.drawLine(pts[4], pts[8])
        p.setBrush(QColor("#20252b"))
        for q in pts[:8]:
            p.drawRect(QRectF(q.x() - 3.5, q.y() - 3.5, 7, 7))
        p.drawEllipse(pts[8], 5, 5)
        m = rect.center()
        p.drawLine(m - QPointF(5, 0), m + QPointF(5, 0))
        p.drawLine(m - QPointF(0, 5), m + QPointF(0, 5))
        p.restore()

    def begin_transform(self, pos, pt):
        from ..nodes.curves import path

        items = self.shapes()
        handle = -1
        if (
            0 <= self.selected < len(items)
            and "frame_points" not in items[self.selected]
        ):
            rect, pts, _ = self.bounds(items[self.selected])
            dist = [(q - pos).manhattanLength() for q in pts]
            if min(dist) < 11:
                handle = dist.index(min(dist))
        if handle < 0:
            self.selected = -1
            for j in reversed(range(len(items))):
                if "frame_points" in items[j] or not self.layer_visible(items[j]):
                    continue
                poly = QPolygonF(
                    [self.screen(x) for x in path(items[j], self.c.graph.current_frame)]
                )
                if poly.containsPoint(pos, Qt.OddEvenFill):
                    self.selected = j
                    break
        if self.selected >= 0:
            self.original = copy.deepcopy(items[self.selected])
            self.work = copy.deepcopy(self.original)
            self.drag = ("transform", handle, np.array(pt))
        self.c.update()

    def transform(self, pt, shift):
        _, h, first = self.drag
        rect, handles, center = self.bounds(self.original)
        mat = np.eye(2)
        delta = np.zeros(2)
        if h < 0:
            delta = pt - first
        elif h == 8:
            a = first - center
            b = pt - center
            angle = np.arctan2(b[1], b[0]) - np.arctan2(a[1], a[0])
            if shift:
                angle = round(angle * 12 / np.pi) * np.pi / 12
            self.work["angle"] = self.original.get("angle", 0.0) + float(angle)
            c, s = np.cos(angle), np.sin(angle)
            mat = np.array([[c, -s], [s, c]])
        else:
            center = np.array(self.coords(handles[[3, 2, 1, 0, 5, 4, 7, 6][h]]))
            diff = first - center
            scale = np.divide(pt - center, diff, out=np.ones(2), where=abs(diff) > 1e-5)
            if h in (4, 5):
                scale[0] = 1
            if h in (6, 7):
                scale[1] = 1
            if shift:
                scale[:] = scale[np.argmax(abs(scale - 1))]
            mat = np.diag(np.clip(scale, 0.01, 100))
        self.work["points"] = (
            (np.array(self.original["points"]) - center) @ mat.T + center + delta
        ).tolist()
        if self.original.get("handles"):
            self.work["handles"] = (np.array(self.original["handles"]) @ mat.T).tolist()


import copy
