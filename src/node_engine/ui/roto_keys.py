"""Timeline editing of per-shape Roto keys."""

import copy
from PySide6.QtCore import Qt, QPointF, QEvent
from PySide6.QtGui import QPainter, QColor, QPolygonF, QKeySequence
from PySide6.QtWidgets import QMenu, QToolTip
from ..nodes.curves import geometry, at_frame


class RotoKeys:
    key_drag = None
    key_offset = 0
    key_clip = None
    key_context = None

    def active_keys(self):
        tools = getattr(self, "roto_tools", None)
        if (
            not tools
            or not tools.node
            or self.graph.nodes.get(tools.node.name) is not tools.node
        ):
            return None
        shapes = tools.raw()
        idx = tools.selected if 0 <= tools.selected < len(shapes) else 0
        context = (tools.node, idx, len(shapes))
        if self.key_context != context:
            self.key_context = context
            self.selected_keys = set()
            self.key_drag = None
            self.key_offset = 0
        if not shapes or "frame_points" in shapes[idx]:
            return None
        keys = shapes[idx].get("shape_keys", {})
        self.selected_keys.intersection_update(map(int, keys))
        return tools, idx, keys

    def paint_keys(self):
        active = self.active_keys()
        if not active:
            return
        _, _, keys = active
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QColor("#172329"))
        for selected in (False, True):
            for k in keys:
                f = int(k)
                if (f in self.selected_keys) != selected:
                    continue
                if selected:
                    f += self.key_offset
                if self.graph.first_frame <= f <= self.graph.last_frame:
                    x = self._frame_to_x(f)
                    p.setBrush(
                        QColor(
                            "#ff9c46"
                            if selected
                            else "#ffd166"
                            if f == self.graph.current_frame
                            else "#40e5bb"
                        )
                    )
                    p.drawPolygon(
                        QPolygonF(
                            [
                                QPointF(x + dx, 7 + dy)
                                for dx, dy in [(0, -6), (6, 0), (0, 6), (-6, 0)]
                            ]
                        )
                    )
        p.end()

    def hit(self, pos, keys):
        if not keys or pos.y() > 15:
            return None
        f = min(map(int, keys), key=lambda i: abs(self._frame_to_x(i) - pos.x()))
        return f if abs(self._frame_to_x(f) - pos.x()) <= 7 else None

    def press_key(self, e):
        active = self.active_keys()
        if not active:
            return False
        tools, i, keys = active
        f = self.hit(e.position(), keys)
        self.setFocus(Qt.MouseFocusReason)
        if e.button() == Qt.RightButton:
            if f is not None and f not in self.selected_keys:
                self.selected_keys = {f}
            dest = f if f is not None else self._x_to_frame(e.position().x())
            menu = QMenu(self)
            for cmd, label, enabled in [
                ("copy", "Copy keys    Ctrl+C", self.selected_keys),
                ("paste", f"Paste at frame {dest}    Ctrl+V", self.key_clip),
                ("delete", "Delete keys    Del", self.selected_keys),
            ]:
                a = menu.addAction(label)
                a.setEnabled(bool(enabled))
                a.triggered.connect(lambda checked=False, op=cmd: self.change(op, dest))
            self.update()
            menu.exec(e.globalPosition().toPoint())
            return True
        if e.button() != Qt.LeftButton:
            return False
        if f is None:
            self.selected_keys.clear()
            self.update()
            return False
        if e.modifiers() & Qt.ShiftModifier and self.selected_keys:
            anchor = min(self.selected_keys, key=lambda a: abs(f - a))
            self.selected_keys.update(
                int(k) for k in keys if min(f, anchor) <= int(k) <= max(f, anchor)
            )
        elif e.modifiers() & Qt.ControlModifier:
            self.selected_keys.symmetric_difference_update([f])
        elif f not in self.selected_keys:
            self.selected_keys = {f}
        if f in self.selected_keys:
            self.key_drag = (f, e.position().x())
        self.key_offset = 0
        self.update()
        return True

    def move_key(self, e):
        if self.key_drag is None:
            return False
        f, x = self.key_drag
        dx = e.position().x() - x
        delta = self._x_to_frame(self._frame_to_x(f) + dx) - f if abs(dx) > 1 else 0
        self.key_offset = max(
            self.graph.first_frame - min(self.selected_keys),
            min(self.graph.last_frame - max(self.selected_keys), delta),
        )
        QToolTip.showText(
            e.globalPosition().toPoint(), f"Frame {f + self.key_offset}", self
        )
        self.update()
        return True

    def release_key(self, e):
        if self.key_drag is None:
            return False
        self.move_key(e)
        f = self.key_drag[0]
        offset = self.key_offset
        self.key_drag = None
        self.key_offset = 0
        QToolTip.hideText()
        if offset:
            self.change("move", offset)
        else:
            self.frame_changed.emit(f)
        self.update()
        return True

    def change(self, cmd, dest):
        active = self.active_keys()
        if not active:
            return
        tools, i, keys = active
        frames = sorted(self.selected_keys)
        if not frames and cmd != "paste":
            return
        items = copy.deepcopy(tools.raw())
        s = items[i]
        table = s.setdefault("shape_keys", {})
        if cmd == "copy":
            self.key_clip = (
                s.get("tool"),
                {f - frames[0]: copy.deepcopy(keys[str(f)]) for f in frames},
            )
            return
        if cmd == "paste":
            if not self.key_clip:
                return
            tool, poses = self.key_clip
            if tool != s.get("tool") or any(
                len(v["points"]) != len(s["points"]) for v in poses.values()
            ):
                return self.message(
                    "Select a matching Roto shape with the same point count."
                )
            insert = {dest + delta: v for delta, v in poses.items()}
        else:
            insert = {f + dest: keys[str(f)] for f in frames} if cmd == "move" else {}
            for f in frames:
                table.pop(str(f))
        if any(f < self.graph.first_frame or f > self.graph.last_frame for f in insert):
            return self.message("Keys would fall outside the frame range.")
        if any(str(f) in table for f in insert):
            return self.message("Frame already has a key. Move or delete it first.")
        table.update({str(f): copy.deepcopy(v) for f, v in insert.items()})
        for k in ("angle", "handles"):
            s.pop(k, None)
        if table:
            s.update(copy.deepcopy(table[str(min(map(int, table)))]))
        else:
            s.update(
                copy.deepcopy(
                    geometry(at_frame(tools.raw()[i], self.graph.current_frame))
                )
            )
            s.pop("shape_keys", None)
        self.selected_keys = set(insert)
        tools.save(items)
        if insert:
            self.frame_changed.emit(min(insert))
        self.update()

    def message(self, text):
        QToolTip.showText(self.mapToGlobal(self.rect().center()), text, self)

    def keyPressEvent(self, e):
        if self.active_keys():
            if e.key() == Qt.Key_Escape:
                self.key_drag = None
                self.key_offset = 0
                self.selected_keys.clear()
                self.update()
                return
            if self.key_drag is not None:
                return
            if e.matches(QKeySequence.Copy):
                return self.change("copy", self.graph.current_frame)
            if e.matches(QKeySequence.Paste):
                return self.change("paste", self.graph.current_frame)
            if e.key() in (Qt.Key_Delete, Qt.Key_Backspace):
                return self.change("delete", 0)
        super().keyPressEvent(e)
