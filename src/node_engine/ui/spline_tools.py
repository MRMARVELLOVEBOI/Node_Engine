"""Viewer editing and key management for Roto Engine."""

from PySide6.QtCore import Qt, QEvent
from PySide6.QtGui import QPen, QColor
from PySide6.QtWidgets import QInputDialog, QProgressDialog, QApplication
from ..nodes.splines import sample, outline, propagate
from ..nodes.studio import mono
import numpy as np


class SplineTools:
    drag_vertex = None
    draft = None

    def paint_shape(self, p, screen, n):
        f = str(self.g.current_frame)
        draft = self.draft
        pts = draft if draft is not None else n.shape(f)
        if pts:
            locked = f in n.state.get("keys", {})
            tint = QColor("#ffcc53" if locked else "#5bf8d6")
            p.setPen(QPen(tint, 1.5))
            line = [screen(x) for x in (sample(pts) if draft is None else pts)]
            for a, b in zip(line, line[1:] + (line[:1] if draft is None else [])):
                p.drawLine(a, b)
            p.setBrush(QColor("#10151d"))
            for pt in pts:
                p.drawEllipse(screen(pt), 4, 4)
            if draft is not None and len(draft) >= 3:
                p.setBrush(Qt.NoBrush)
                p.setPen(QPen(QColor("#ffbe48"), 2))
                p.drawEllipse(screen(draft[0]), 9, 9)
        else:
            for x, y, keep in n.state.get(f, []):
                p.setPen(QPen(QColor("#54ff99" if keep else "#ff5959"), 2))
                p.drawEllipse(screen((x, y)), 6, 6)

    def commit_key(self, points):
        n = self.active
        f = str(self.g.current_frame)
        self.g.push_undo()
        n.state.setdefault("keys", {})[f] = np.array(points).tolist()
        n.state.get("generated", {}).pop(f, None)
        self.status.setText(f"Locked frame {f} • {len(points)} points")
        self.mark.update()
        self.w.viewer.refresh()

    def trace(self):
        n = self.active
        f = self.g.current_frame
        src = self.g.evaluate_node(n.get_input(0), f)
        if src is None:
            raise ValueError("Connect footage first.")
        keys = n.state.get("keys", {})
        ref = keys[min(keys, key=lambda k: abs(int(k) - f))] if keys else None
        pts = outline(n.auto_mask(src, f), len(ref) if ref else 32)
        if ref:
            pts = min(
                (
                    np.roll(v, j, axis=0)
                    for v in [pts, pts[::-1]]
                    for j in range(len(pts))
                ),
                key=lambda x: np.square(x - ref).sum(),
            )
        self.draft = None
        self.commit_key(pts)

    def new_shape(self):
        self._shape_frame = self.g.current_frame
        self.draft = []
        self.status.setText(
            "Click around the subject. Click the first point to close or press Finish. Right-click cancels."
        )
        self.mark.update()

    def finish_shape(self):
        if self.draft is None:
            return
        if len(self.draft) < 3:
            raise ValueError("Draw at least three points.")
        keys = self.active.state.get("keys", {})
        if keys and len(next(iter(keys.values()))) != len(self.draft):
            raise ValueError(
                "Match the existing point count or edit the propagated outline."
            )
        pts = self.draft
        self.draft = None
        self.commit_key(pts)

    def edit(self, e, point, n):
        k = str(self.g.current_frame)
        press = e.type() == QEvent.MouseButtonPress
        if self.draft is not None:
            if press and e.button() == Qt.LeftButton and len(self.draft) >= 3:
                x, y = self.draft[0]
                buf = self.canvas.buf_a
                delta = e.position() - self.canvas._image_to_widget(
                    x * buf.width, y * buf.height
                )
                if delta.x() ** 2 + delta.y() ** 2 <= 100:
                    self.safe(self.finish_shape)
                    return True
            if press and e.button() == Qt.RightButton:
                self.draft = None
            elif (
                press
                and e.button() == Qt.LeftButton
                and all(0 <= v <= 1 for v in point)
            ):
                self.draft.append(point)
            self.mark.update()
            return True
        pts = n.shape(k)
        if not pts:
            return False
        if press and e.button() == Qt.LeftButton:
            b = self.canvas.buf_a
            distances = [
                (
                    self.canvas._image_to_widget(x * b.width, y * b.height)
                    - e.position()
                ).manhattanLength()
                for x, y in pts
            ]
            if min(distances) < 14:
                self.drag_vertex = int(np.argmin(distances))
                self.commit_key(pts)
            else:
                self.status.setText(
                    "Drag an outline point to correct it. Clear frame to use AI hints."
                )
            return True
        if self.drag_vertex is not None and (
            k not in n.state.get("keys", {}) or self.drag_vertex >= len(pts)
        ):
            self.drag_vertex = None
        if self.drag_vertex is not None:
            if e.type() == QEvent.MouseMove:
                pts[self.drag_vertex] = np.clip(point, 0, 1).tolist()
                self.mark.update()
            elif e.type() == QEvent.MouseButtonRelease:
                self.drag_vertex = None
                self.w.viewer.refresh()
            return True
        return False

    def run_shapes(self, sign):
        n = self.active
        g = self.g
        start = g.current_frame
        shape = n.shape(start)
        if not shape:
            raise ValueError("Trace AI or draw a shape first.")
        bound = g.last_frame if sign > 0 else g.first_frame
        if (bound - start) * sign <= 0:
            raise ValueError("Choose a frame inside the project range.")
        end, ok = QInputDialog.getInt(
            self.w,
            "Propagate spline",
            "End frame",
            start + sign * min(24, abs(bound - start)),
            min(start + sign, bound),
            max(start + sign, bound),
        )
        if not ok:
            return
        keys = dict(n.state.get("keys", {}))
        keys[str(start)] = shape
        from ..core.video_preview import preview_scale
        from ..nodes.splines import correct_outline

        smart = self.smart_edges.isChecked()
        current = None

        def correct(f, pts):
            return correct_outline(pts, n.auto_mask(current, f))

        self.w.timeline.stop_playback()
        progress = QProgressDialog("Propagating outline", "Cancel", 0, 0, self.w)
        progress.setWindowModality(Qt.WindowModal)
        progress.show()

        def read(f):
            nonlocal current
            progress.setLabelText(f"Propagating outline • frame {f}")
            QApplication.processEvents()
            if progress.wasCanceled():
                raise InterruptedError
            if smart:
                with preview_scale(min(g.proxy_scale, 960 / g.format.width)):
                    buf = g.evaluate_node(n.get_input(0), f)
                current = buf
            else:
                buf = g.evaluate_node(n.get_input(0), f)
            if buf is None:
                raise ValueError(f"Missing input at frame {f}")
            return mono(buf)

        try:
            result = propagate(keys, start, end, read, correct if smart else None)
        except InterruptedError:
            return
        finally:
            progress.close()
        g.push_undo()
        n.state["keys"] = keys
        generated = n.state.setdefault("generated", {})
        generated.update(result)
        for key in keys:
            generated.pop(key, None)
        self.status.setText(f"{len(result)} frames updated • {len(keys)} locked keys")
        self.w.viewer.refresh()

    def bake_roto(self):
        n = self.active
        g = self.g
        frames = {**n.state.get("generated", {}), **n.state.get("keys", {})}
        if not frames:
            raise ValueError("Create a spline first.")
        shapes = {
            k: [
                [float(x * g.format.width), float((1 - y) * g.format.height)]
                for x, y in sample(pts)
            ]
            for k, pts in frames.items()
        }
        g.push_undo()
        target = g.create_node(
            "Roto", x=n.x + 200, y=n.y + 90, selected_node=n.get_input(0)
        )
        target.set_val(
            "shapes",
            [
                dict(
                    name="Roto Engine",
                    points=next(iter(shapes.values())),
                    frame_points=shapes,
                )
            ],
        )
        target.set_val("feather", n.val("feather"))
        self.w.refresh_all()
        self.status.setText(f"Created {target.name} with {len(shapes)} frames")
        return target
