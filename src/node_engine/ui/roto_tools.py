"""Interactive Roto controls. Shape coordinates are full-resolution, bottom-left origin."""

import copy
import numpy as np
import cv2 as cv
from PySide6.QtCore import QObject, QEvent, Qt, QPointF
from PySide6.QtGui import QPen, QColor, QPolygonF
from PySide6.QtWidgets import (
    QToolBar,
    QWidget,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QPushButton,
    QSizePolicy,
)

TOOLS = [
    "Bézier",
    "Cusped Bézier",
    "B-spline",
    "Ellipse",
    "Rectangle",
    "Cusped Rectangle",
    "Freehand",
    "Edit",
    "Transform",
]
from ..nodes.curves import path, at_frame, geometry


def box(tool, first, last):
    x, y = np.minimum(first, last)
    u, v = np.maximum(first, last)
    w, h = u - x, v - y
    if tool == "Ellipse":
        points = [
            [(x + u) / 2, y],
            [u, (y + v) / 2],
            [(x + u) / 2, v],
            [x, (y + v) / 2],
        ]
        handles = [
            [w * 0.276142, 0],
            [0, h * 0.276142],
            [-w * 0.276142, 0],
            [0, -h * 0.276142],
        ]
    elif tool == "Rectangle":
        r = min(w, h) * 0.16
        k = r * 0.552285
        points = [
            [x + r, y],
            [u - r, y],
            [u, y + r],
            [u, v - r],
            [u - r, v],
            [x + r, v],
            [x, v - r],
            [x, y + r],
        ]
        handles = [[k, 0], [k, 0], [0, k], [0, k], [-k, 0], [-k, 0], [0, -k], [0, -k]]
    else:
        points = [[x, y], [u, y], [u, v], [x, v]]
        handles = [[0.0, 0.0]] * 4
    return dict(tool=tool, points=points, handles=handles)


from .roto_sidebar import TransformTools, sidebar
from .roto_layers import RotoLayerPanel


class DrawTools(QObject, TransformTools):
    def __init__(self, viewer):
        super().__init__(viewer)
        self.c = viewer.canvas_2d
        self.c.tools = self
        self.c.installEventFilter(self)
        self.node = None
        self.selected = -1
        self.active_layer = "Layer 1"
        self.drag = None
        self.work = None
        self.first = None
        sidebar(self, viewer, TOOLS)
        self.redo_points = []
        viewer.btn_3d.toggled.connect(
            lambda on: self.bar.setVisible(not on and self.node is not None)
        )
        self.viewer = viewer
        self.press_pos = None
        self.scrubber = None
        self.handles = []
        self.layer_panel = RotoLayerPanel(self)

    @property
    def tool(self):
        return self.menu.currentText()

    @property
    def draft(self):
        return self.c._roto_draft

    def activate(self, n):
        n = n if n and n.NODE_CLASS == "Roto" else None
        if n is not self.node:
            self.node = n
            self.selected = -1
            self.cancel()
        self.bar.setVisible(n is not None and not self.viewer.btn_3d.isChecked())
        self.layer_panel.activate(n)
        if self.scrubber:
            self.scrubber.update()

    def cancel(self, *_):
        self.drag = self.work = self.first = None
        self.handles = []
        self.redo_points = []
        self.draft.clear()
        self.info.setText(
            {
                "Edit": "Alt-drag tangent • Ctrl-click removes point",
                "Freehand": "Drag to draw",
                "Bézier": "Drag for tangents • Click start to close",
            }.get(
                self.tool,
                "Drag bounds • Shift = equal sides"
                if self.tool in TOOLS[3:6]
                else "Click start or Enter to close",
            )
        )
        self.c.update()

    def screen(self, pt):
        g = self.c.graph
        return self.c._image_to_widget(
            pt[0] * g.proxy_scale / getattr(self.c, "play_ratio", 1.0),
            (g.format.height - pt[1])
            * g.proxy_scale
            / getattr(self.c, "play_ratio", 1.0),
        )

    def coords(self, pos):
        x, y = self.c._widget_to_image(pos)
        g = self.c.graph
        return [float(x / g.proxy_scale), float(g.format.height - y / g.proxy_scale)]

    def near(self, pos, p):
        q = self.screen(p) - pos
        return q.x() ** 2 + q.y() ** 2

    def raw(self):
        return self.node.val("shapes", self.c.graph.current_frame) or []

    def shapes(self):
        return [at_frame(item, self.c.graph.current_frame) for item in self.raw()]

    def layer_visible(self, shape):
        return next(
            (
                item.get("visible", True)
                for item in shape.get("_roto_layers", [])
                if item.get("name") == shape.get("layer", "Layer 1")
            ),
            True,
        )

    def key_edit(self, shape, removed=None):
        items = copy.deepcopy(self.raw())
        base = items[self.selected]
        current = self.c.graph.current_frame
        keys = base.setdefault("shape_keys", {})
        if not keys:
            keys[str(self.c.graph.first_frame)] = copy.deepcopy(geometry(base))
        if removed is not None:
            for pose in keys.values():
                pose["points"].pop(removed)
                if pose.get("handles"):
                    pose["handles"].pop(removed)
        if "tool" in shape:
            base["tool"] = shape["tool"]
        if shape.get("handles"):
            for pose in keys.values():
                pose.setdefault("handles", [[0, 0] for _ in pose["points"]])
        keys[str(current)] = copy.deepcopy(geometry(shape))
        base.update(keys[str(min(map(int, keys)))])
        self.save(items)

    def save(self, shapes):
        self.c.graph.push_undo()
        self.node.set_val("shapes", shapes)
        self.cancel()
        self.c.knob_edited.emit()
        if self.scrubber:
            self.scrubber.update()
        self.c.update()

    def delete(self):
        items = copy.deepcopy(self.raw())
        if 0 <= self.selected < len(items):
            items.pop(self.selected)
            self.selected = -1
            self.save(items)
        else:
            self.info.setText("Select a point in Edit first")

    def history(self, redo):
        if not self.node:
            return False
        if self.drag:
            self.cancel()
            return True
        if redo and self.redo_points:
            pt, h = self.redo_points.pop()
            self.draft.append(pt)
            self.handles.append(h)
        elif not redo and self.draft:
            self.redo_points.append((self.draft.pop(), self.handles.pop()))
        else:
            return False
        self.c.update()
        return True

    def current(self):
        return dict(points=self.draft, tool=self.tool, handles=self.handles)

    def finish(self):
        if self.drag and self.drag[0] in ("edit", "transform"):
            return
        shape = copy.deepcopy(self.work or self.current())
        if len(shape["points"]) < 3:
            return
        if shape["tool"] == "Freehand":
            p = cv.approxPolyDP(
                np.float32(shape["points"]),
                max(0.5, 1.2 / max(0.001, self.c.zoom * self.c.graph.proxy_scale)),
                True,
            )
            shape["points"] = p.reshape(-1, 2).tolist()
            shape.pop("handles", None)
        if (
            len(shape["points"]) < 3
            or abs(cv.contourArea(np.float32(path(shape, 0)))) < 0.01
        ):
            self.cancel()
            return
        items = copy.deepcopy(self.raw())
        shape["shape_keys"] = {
            str(self.c.graph.current_frame): copy.deepcopy(geometry(shape))
        }
        shape["layer"] = self.active_layer
        shape["_roto_layers"] = copy.deepcopy(self.layer_panel.memory)
        self.selected = len(items)
        shape["name"] = self.tool + " " + str(len(items) + 1)
        items.append(shape)
        self.save(items)

    def pick(self, pos):
        best = 101
        winner = None
        for j, sh in enumerate(self.shapes()):
            if "frame_points" in sh or not self.layer_visible(sh):
                continue
            for i, pt in enumerate(sh["points"]):
                for sign in (0, 1, -1):
                    if sign and (j != self.selected or not sh.get("handles")):
                        continue
                    d = self.near(
                        pos,
                        np.array(pt) + sign * np.array(sh["handles"][i])
                        if sign
                        else pt,
                    )
                    if d < best:
                        best = d
                        winner = (j, i, sign)
        return winner

    def eventFilter(self, obj, e):
        if (
            not self.node
            or self.node is not self.c.active_node
            or self.c._picking_color
        ):
            return False
        kind = e.type()
        if kind == QEvent.KeyPress:
            if e.key() == Qt.Key_V:
                self.menu.setCurrentIndex((self.menu.currentIndex() + 1) % len(TOOLS))
                return True
            if e.key() == Qt.Key_Escape:
                self.cancel()
                return True
            if e.key() in [Qt.Key_Enter, Qt.Key_Return]:
                self.finish()
                return True
            if e.key() == Qt.Key_Backspace and self.draft:
                self.draft.pop()
                self.handles and self.handles.pop()
                self.c.update()
                return True
            return False
        if kind not in (
            QEvent.MouseButtonPress,
            QEvent.MouseMove,
            QEvent.MouseButtonRelease,
        ):
            return False
        if (
            kind == QEvent.MouseButtonPress
            and e.button() == Qt.RightButton
            and self.draft
        ):
            self.finish()
            return True
        if kind != QEvent.MouseMove and e.button() != Qt.LeftButton:
            return False
        if kind != QEvent.MouseButtonPress and not self.drag:
            return False
        timeline = getattr(self.viewer.window(), "timeline", None)
        if kind == QEvent.MouseButtonPress and timeline and timeline.playing_dir:
            timeline.stop_playback()
        pos = e.position()
        pt = self.coords(pos)
        if kind == QEvent.MouseButtonPress:
            self.press_pos = QPointF(pos)
            self.c.setFocus()
            if self.scrubber:
                self.scrubber.update()
            if self.tool == "Transform":
                self.begin_transform(pos, pt)
                return True
            self.redo_points = []
            if self.tool == "Edit" and e.modifiers() & Qt.ControlModifier:
                hit = self.pick(pos)
                if hit:
                    j, i, _ = hit
                    items = copy.deepcopy(self.shapes())
                    item = items[j]
                    if len(item["points"]) > 3:
                        item["points"].pop(i)
                        if item.get("handles"):
                            item["handles"].pop(i)
                        self.selected = j
                        self.key_edit(item, removed=i)
                return True
            if self.tool == "Edit":
                hit = self.pick(pos)
                if not hit:
                    self.selected = -1
                    self.c.update()
                    return True
                j, i, sign = hit
                self.selected = j
                self.work = copy.deepcopy(self.shapes()[j])
                if e.modifiers() & Qt.AltModifier:
                    sign = 1
                self.drag = ("edit", i, sign)
            elif self.tool in TOOLS[3:6]:
                self.first = pt
                self.drag = ("box",)
            elif self.tool == "Freehand":
                self.draft.append(pt)
                self.drag = ("free",)
            elif len(self.draft) >= 3 and self.near(pos, self.draft[0]) <= 100:
                self.finish()
            else:
                self.draft.append(pt)
                self.handles.append([0.0, 0.0])
                self.drag = ("vertex",)
        else:
            op = self.drag[0]
            if op == "transform":
                self.transform(np.array(pt), e.modifiers() & Qt.ShiftModifier)
            if op == "edit":
                _, i, sign = self.drag
                if sign:
                    self.work["tool"] = "Bézier"
                    h = self.work.setdefault(
                        "handles", [[0, 0] for _ in self.work["points"]]
                    )
                    h[i] = ((np.array(pt) - self.work["points"][i]) * sign).tolist()
                else:
                    self.work["points"][i] = pt
            if op == "vertex" and self.tool == "Bézier":
                self.handles[-1] = (np.array(pt) - self.draft[-1]).tolist()
            if op == "box":
                if e.modifiers() & Qt.ShiftModifier:
                    delta = np.array(pt) - self.first
                    pt = np.array(self.first) + np.where(delta < 0, -1, 1) * max(
                        abs(delta)
                    )
                self.work = box(self.tool, self.first, pt)
            if op == "free" and self.near(pos, self.draft[-1]) > 4:
                self.draft.append(pt)
            if kind == QEvent.MouseButtonRelease:
                if op in ("edit", "transform"):
                    items = self.shapes()
                    if (
                        pos - self.press_pos
                    ).manhattanLength() >= 1 and self.work != items[self.selected]:
                        self.key_edit(self.work)
                    self.work = None
                if op in ("box", "free"):
                    self.finish()
                    self.cancel()
                self.drag = None
        self.c.update()
        return True

    def paint(self, p):
        if self.node is None:
            return
        p.save()
        p.setRenderHint(
            p.Antialiasing if hasattr(p, "Antialiasing") else p.RenderHint.Antialiasing
        )
        p.setBrush(Qt.NoBrush)
        for j, shape in enumerate(self.shapes()):
            if not self.layer_visible(shape):
                continue
            if (
                self.work
                and self.drag
                and self.drag[0] in ("edit", "transform")
                and self.selected == j
            ):
                shape = self.work
            transforming = self.tool == "Transform" and "frame_points" not in shape
            self.paint_one(p, shape, True, j == self.selected and not transforming)
            if transforming and j == self.selected:
                self.draw_bounds(p, shape)
        if self.work and self.first is not None:
            self.paint_one(p, self.work, True, False)
        if self.draft:
            self.paint_one(p, self.current(), False, True)
        p.restore()

    def paint_one(self, p, shape, closed, selected):
        arr = path(shape, self.c.graph.current_frame)
        if not len(arr):
            return
        p.save()
        p.setPen(QPen(QColor("#35f0ac" if closed else "#ffb84a"), 1.6))
        poly = QPolygonF([self.screen(pt) for pt in arr])
        if closed:
            p.drawPolygon(poly)
        else:
            if shape["tool"] in ("Bézier", "B-spline") and len(arr) >= 72:
                poly = QPolygonF(list(poly)[:-23])
            p.drawPolyline(poly)
        if "frame_points" not in shape and self.tool != "Transform":
            for i, pt in enumerate(shape["points"]):
                q = self.screen(pt)
                if selected and shape.get("handles") and any(shape["handles"][i]):
                    p.save()
                    p.setPen(QPen(QColor("#74caff"), 1))
                    for sign in (-1, 1):
                        end = self.screen(
                            np.array(pt) + sign * np.array(shape["handles"][i])
                        )
                        p.drawLine(q, end)
                        p.drawEllipse(end, 3, 3)
                    p.restore()
                p.setBrush(QColor("#102323"))
                p.drawEllipse(q, 3, 3)
            if not closed and len(shape["points"]) >= 3:
                p.setBrush(Qt.NoBrush)
                p.drawEllipse(self.screen(shape["points"][0]), 9, 9)
        p.restore()
