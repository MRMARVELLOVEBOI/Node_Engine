"Nuke-style Timeline & Playback Transport bar with cache indicator and keyframe ticks."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
from typing import Optional
import time
from PySide6.QtCore import Qt
from PySide6.QtCore import QTimer
from PySide6.QtCore import Signal
from PySide6.QtGui import QColor
from PySide6.QtGui import QMouseEvent
from PySide6.QtGui import QPainter
from PySide6.QtGui import QPen
from PySide6.QtWidgets import QHBoxLayout
from PySide6.QtWidgets import QLabel
from PySide6.QtWidgets import QPushButton
from PySide6.QtWidgets import QSpinBox
from PySide6.QtWidgets import QVBoxLayout
from PySide6.QtWidgets import QWidget
from node_engine.core.graph import NodeGraph


from .roto_keys import RotoKeys


class TimelineScrubber(RotoKeys, QWidget):
    "Custom painted Nuke timeline bar with green cached frames and orange keyframe ticks."

    frame_changed = Signal(int)

    @_original(24)
    def __init__(self, graph: NodeGraph, parent: Optional[QWidget] = None) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    def _x_to_frame(self, x: float) -> int:
        f0 = self.graph.first_frame
        f1 = max(f0 + 1, self.graph.last_frame)
        t = max(0.0, min(1.0, (x - 10.0) / max(1.0, self.width() - 20.0)))
        return int(round(f0 + t * (f1 - f0)))

    def _frame_to_x(self, frame: int) -> float:
        f0 = self.graph.first_frame
        f1 = max(f0 + 1, self.graph.last_frame)
        t = (frame - f0) / float(f1 - f0)
        return 10.0 + t * max(1.0, self.width() - 20.0)

    @_original(43)
    def paintEvent(self, event) -> None:
        raise NotImplementedError

    _paint_base = paintEvent

    def paintEvent(self, event):
        self._paint_base(event)
        self.paint_keys()
        ram = getattr(self.graph, "ram", None)
        if ram and ram.frames:
            p = QPainter(self)
            first = self.graph.first_frame
            step = (self.width() - 20) / max(1, self.graph.last_frame - first + 1)
            for start in ram.frames:
                if start - 1 in ram.frames:
                    continue
                end = start + 1
                while end in ram.frames:
                    end += 1
                p.fillRect(
                    10 + round((start - first) * step),
                    self.height() - 3,
                    max(1, round((end - start) * step)),
                    3,
                    QColor("#20d4db"),
                )
            p.end()

    def mousePressEvent(self, event):
        if self.press_key(event):
            return
        if event.button() == Qt.MouseButton.LeftButton:
            self._dragging = True
            self.frame_changed.emit(self._x_to_frame(event.position().x()))
            return None

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self.move_key(event):
            return
        if self._dragging:
            self.frame_changed.emit(self._x_to_frame(event.position().x()))
            return None

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if self.release_key(event):
            return
        self._dragging = False


class TimelineWidget(QWidget):
    "Complete Nuke playback & frame-range bar."

    frame_changed = Signal(int)

    @_original(107)
    def __init__(self, graph: NodeGraph, parent: Optional[QWidget] = None) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    def sync_from_graph(self) -> None:
        self.spin_first.blockSignals(True)
        self.spin_last.blockSignals(True)
        self.spin_cur.blockSignals(True)
        self.spin_fps.blockSignals(True)
        self.spin_first.setValue(self.graph.first_frame)
        self.spin_last.setValue(self.graph.last_frame)
        self.spin_cur.setValue(self.graph.current_frame)
        self.spin_fps.setValue(int(self.graph.fps))
        self.spin_first.blockSignals(False)
        self.spin_last.blockSignals(False)
        self.spin_cur.blockSignals(False)
        self.spin_fps.blockSignals(False)
        self.scrubber.update()

    def _on_range_changed(self) -> None:
        self.graph.first_frame = self.spin_first.value()
        self.graph.last_frame = max(self.graph.first_frame + 1, self.spin_last.value())
        self.scrubber.update()

    def _on_fps_changed(self, fps: int) -> None:
        self.graph.fps = float(fps)
        if self.playing_dir != 0:
            self.start_playback(self.playing_dir)
            return None

    def set_frame(self, frame: int) -> None:
        clamped = max(self.graph.first_frame, min(self.graph.last_frame, int(frame)))
        ram = getattr(self.graph, "ram", None)
        if (
            ram
            and ram.timer.isActive()
            and (not self.playing_dir or clamped != self._shown)
        ):
            ram.priority = clamped
        self.graph.current_frame = clamped
        self.spin_cur.blockSignals(True)
        self.spin_cur.setValue(clamped)
        self.spin_cur.blockSignals(False)
        self.scrubber.update()
        self.frame_changed.emit(clamped)

    def start_playback(self, direction=1):
        if hasattr(self.graph, "ram"):
            self.graph.ram.prepare(direction)
        self.playing_dir = direction
        self._anchor = self.graph.current_frame
        self._shown = self._anchor
        self._epoch = time.perf_counter()
        self._elapsed_frames = 0
        self.timer.setTimerType(Qt.PreciseTimer)
        self.timer.start(4)

    def stop_playback(self):
        if hasattr(self.graph, "ram"):
            self.graph.ram.cancel()
        was_playing = self.playing_dir
        self.playing_dir = 0
        self.timer.stop()
        if was_playing:
            self.frame_changed.emit(self.graph.current_frame)

    def toggle_playback(self):
        if self.playing_dir or (
            hasattr(self.graph, "ram") and self.graph.ram.timer.isActive()
        ):
            self.stop_playback()
        else:
            self.start_playback(1)

    def _tick(self):
        if not self.playing_dir:
            return
        g = self.graph
        now = time.perf_counter()
        if self._shown != g.current_frame:
            self._anchor = self._shown = g.current_frame
            self._elapsed_frames = 0
            self._epoch = now
        step = int((now - self._epoch) * max(1, g.fps) + 0.01)
        if step <= self._elapsed_frames:
            return
        first = g.first_frame
        self._shown = first + (self._anchor - first + step * self.playing_dir) % max(
            1, g.last_frame - first + 1
        )
        self._elapsed_frames = step
        self.set_frame(self._shown)
