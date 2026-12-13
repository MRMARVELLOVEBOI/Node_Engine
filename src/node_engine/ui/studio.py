from pathlib import Path
import copy, json
import cv2 as cv
import numpy as np
from PySide6.QtCore import Qt, QObject, QEvent, QTimer, QSettings, QPointF
from PySide6.QtGui import (
    QImage,
    QPixmap,
    QKeySequence,
    QShortcut,
    QColor,
    QPainter,
    QPen,
)
from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QDockWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QComboBox,
    QStackedWidget,
    QInputDialog,
    QMessageBox,
    QFileDialog,
    QDialog,
    QSplitter,
    QSpinBox,
    QCheckBox,
    QProgressDialog,
    QApplication,
    QToolBar,
    QScrollArea,
    QSizePolicy,
)
from ..nodes.studio import (
    RotoPaint,
    Tracker,
    CameraTracker,
    Wheels,
    Curves,
    Group,
    analyze,
    STUDIO,
)
from ..nodes import NODE_REGISTRY, filter_nodes, RotoEngine
from ..core.groups import pack, unpack, validate
from .grade_tools import Wheel, Curve, Scope


def button(label, call):
    b = QPushButton(label)
    b.clicked.connect(lambda checked=False: call())
    return b


def row(layout, *widgets):
    h = QHBoxLayout()
    layout.addLayout(h)
    for x in widgets:
        h.addWidget(x)


def combo(names):
    c = QComboBox()
    c.addItems(names)
    return c


class Comparison(QDialog):
    def __init__(self, w):
        super().__init__(w)
        self.w = w
        self.setWindowTitle("A/B • Viewer inputs")
        self.resize(1050, 620)
        l = QVBoxLayout(self)
        self.mode = combo(["Side by side", "Top and bottom", "Difference", "Wipe"])
        self.a = combo([str(i) for i in range(1, 10)])
        self.b = combo([str(i) for i in range(1, 10)])
        self.a.setCurrentIndex(w.graph.active_viewer_input)
        self.b.setCurrentIndex(1 if self.a.currentIndex() == 0 else 0)
        from PySide6.QtWidgets import QSlider

        self.wipe = QSlider(Qt.Horizontal)
        self.wipe.setRange(0, 100)
        self.wipe.setValue(50)
        row(
            l,
            QLabel("A"),
            self.a,
            QLabel("B"),
            self.b,
            self.mode,
            self.wipe,
            button("Full screen", self.full),
        )
        self.split = QSplitter()
        l.addWidget(self.split, 1)
        self.labels = []
        for _ in range(2):
            lab = QLabel()
            lab.setMinimumSize(40, 40)
            lab.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
            lab.setAlignment(Qt.AlignCenter)
            self.split.addWidget(lab)
            self.labels.append(lab)
        self.clock = QTimer(self)
        self.clock.timeout.connect(self.render)
        self.clock.start(180)
        self.wipe.valueChanged.connect(self.render)
        self.mode.currentIndexChanged.connect(self.render)
        self.setAttribute(Qt.WA_DeleteOnClose)

    def full(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def render(self, *_):
        g = self.w.graph
        viewer = g.get_viewer()
        if not viewer:
            return
        mode = self.mode.currentIndex()
        self.split.setOrientation(Qt.Vertical if mode == 1 else Qt.Horizontal)
        self.labels[1].setVisible(mode < 2)
        self.wipe.setVisible(mode == 3)
        a, b = [
            g.evaluate_node(viewer.get_input(c.currentIndex()))
            for c in [self.a, self.b]
        ]
        if mode >= 2:
            if a is None or b is None:
                self.labels[0].setText("Connect both Viewer inputs")
                return
            if a.shape != b.shape:
                b = b.resized(a.width, a.height)
            a = a.copy()
            if mode == 2:
                a.data[..., :3] = abs(a.data[..., :3] - b.data[..., :3])
                a.data[..., 3] = 1
            else:
                x = round(a.width * self.wipe.value() / 100)
                a.data[:, x:] = b.data[:, x:]
        for lab, buf in zip(self.labels, [a, b]):
            if not lab.isVisible():
                continue
            if buf is None:
                lab.setText("Empty Viewer input")
                continue
            pix = self.w.viewer.canvas_2d._buf_to_pixmap(
                buf, 2 ** (self.w.viewer.gain_slider.value() / 10)
            )
            lab.setPixmap(
                pix.scaled(lab.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
            )


class Marker(QWidget):
    def __init__(self, canvas, studio):
        super().__init__(canvas)
        self.studio = studio
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_NoSystemBackground)

    def paintEvent(self, e):
        s = self.studio
        n = s.active
        b = s.canvas.buf_a
        if not isinstance(n, (Tracker, RotoEngine)) or b is None:
            return
        p = QPainter(self)
        p.setPen(QPen(QColor("#ffcb60"), 2))

        def screen(uv):
            return s.canvas._image_to_widget(uv[0] * b.width, uv[1] * b.height)

        if isinstance(n, RotoEngine):
            s.paint_shape(p, screen, n)
            return
        track = n.state.get("points", {})
        pts = [screen(v) for v in track.values()]
        for a, z in zip(pts, pts[1:]):
            p.drawLine(a, z)
        loc = screen(track.get(str(s.g.current_frame), n.val("point")))
        p.drawEllipse(loc, 9, 9)
        p.drawLine(loc - QPointF(15, 0), loc + QPointF(15, 0))
        p.drawLine(loc - QPointF(0, 15), loc + QPointF(0, 15))


from .spline_tools import SplineTools


class Studio(QObject, SplineTools):
    def __init__(self, w):
        super().__init__(w)
        self.w = w
        self.g = w.graph
        self.canvas = w.viewer.canvas_2d
        self.settings = QSettings("NodeEngine", "Studio102")
        self.active = None
        self.stroke = None
        self.anchor = None
        self.saved = None
        self.compare = None
        self.canvas.installEventFilter(self)
        self._shape_frame = None
        self.mark = Marker(self.canvas, self)
        w.dag_view.installEventFilter(self)
        self.keys = json.loads(self.settings.value("shortcuts", "{}"))
        self.dock = QDockWidget("Studio", w)
        self.dock.setObjectName("StudioTools")
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.dock.setWidget(scroll)
        inside = QWidget()
        scroll.setWidget(inside)
        l = QVBoxLayout(inside)
        l.setSpacing(9)
        self.title = QLabel("Select a tool")
        self.title.setStyleSheet("color:#84c8ff;font-size:15px;font-weight:600;")
        l.addWidget(self.title)
        row(
            l,
            *[
                button(label, lambda c=c: self.create(c))
                for label, c in [
                    ("Paint", RotoPaint),
                    ("Track", Tracker),
                    ("Camera", CameraTracker),
                ]
            ],
        )
        row(
            l,
            button("Color wheels", lambda: self.create(Wheels)),
            button("RGB curves", lambda: self.create(Curves)),
        )
        ai = button("Roto Engine  •  AI", lambda: self.create(RotoEngine))
        ai.setStyleSheet("background:#166567;color:white;padding:6px;font-weight:bold")
        l.addWidget(ai)
        self.stack = QStackedWidget()
        l.addWidget(self.stack)
        self.pages = {}
        for cls in [
            None,
            RotoEngine,
            RotoPaint,
            Tracker,
            CameraTracker,
            Wheels,
            Curves,
            Group,
        ]:
            page = QWidget()
            self.stack.addWidget(page)
            panel = QVBoxLayout(page)
            panel.setContentsMargins(0, 0, 0, 0)
            self.pages[cls] = page

            def note(text):
                label = QLabel(text)
                label.setWordWrap(True)
                panel.addWidget(label)

            if cls is None:
                note("Choose a tool above or double-click a Studio node in the graph.")
            if cls is RotoEngine:
                note(
                    "Auto matte runs on each frame. Click to keep a subject. Shift-click to exclude. Use Overlay to see the original image."
                )
                self.smart_edges = QCheckBox("Smart Roto • AI edge correction")
                self.smart_edges.setToolTip(
                    "Refine tracked splines against the matching AI matte. Locked keys stay unchanged."
                )
                panel.addWidget(self.smart_edges)
                self.roto_mode = combo(["Cutout", "Matte", "Overlay", "Alpha"])
                self.roto_mode.activated.connect(self.roto_output)
                panel.addWidget(self.roto_mode)
                row(
                    panel,
                    button("Trace AI", lambda: self.safe(self.trace)),
                    button("Draw", self.new_shape),
                    button("Finish", lambda: self.safe(self.finish_shape)),
                )
                row(
                    panel,
                    button(
                        "← Propagate", lambda: self.safe(lambda: self.run_shapes(-1))
                    ),
                    button(
                        "Propagate →", lambda: self.safe(lambda: self.run_shapes(1))
                    ),
                )
                panel.addWidget(
                    button("Bake to Roto", lambda: self.safe(self.bake_roto))
                )
                note(
                    "Drag vertices to lock corrections. Gold = key, teal = generated. Propagate across two keys to blend both directions."
                )
                row(
                    panel,
                    button("Clear frame", self.roto_clear),
                    button("Track hints", lambda: self.safe(self.roto_track)),
                )
            if cls is RotoPaint:
                note(
                    "Draw in the 2D Viewer. Alt-click sets the clone source. Eraser restores the original input. Adjust radius, color and feather in Properties."
                )
                self.tool = combo(["Brush", "Clone", "Eraser"])
                self.tool.activated.connect(self.set_tool)
                panel.addWidget(self.tool)
                row(
                    panel,
                    button("Undo stroke", lambda: self.erase(False)),
                    button("Clear strokes", lambda: self.erase(True)),
                )
            if cls in [Tracker, CameraTracker]:
                note(
                    "Click a textured point in the 2D Viewer. Choose Stabilize or Match move in Properties."
                    if cls == Tracker
                    else "Use a static scene with parallax. Set focal length and sensor width in Properties. Solved scale is relative."
                )
                panel.addWidget(
                    button(
                        "Track from current frame"
                        if cls == Tracker
                        else "Solve camera from current frame",
                        self.track,
                    )
                )
                if cls == CameraTracker:
                    panel.addWidget(button("Create animated Camera3D", self.bake))
                else:
                    panel.addWidget(button("Create animated Transform", self.bake))
            if cls is Wheels:
                self.wheels = [Wheel(k) for k in ["lift", "gamma", "gain"]]
                row(panel, *self.wheels)
                for wheel in self.wheels:
                    wheel.started.connect(self.g.push_undo)
                    wheel.changed.connect(
                        lambda value, k=wheel.label: self.adjust(k, value)
                    )
                note(
                    "Drag to tint. Right-click to reset. Adjust levels and mix in Properties."
                )
            if cls is Curves:
                self.channel = combo(["Master", "R", "G", "B"])
                panel.addWidget(self.channel)
                self.curve = Curve()
                panel.addWidget(self.curve)
                self.channel.currentIndexChanged.connect(self.load_curve)
                self.curve.started.connect(self.g.push_undo)
                self.curve.changed.connect(
                    lambda v: self.adjust(self.channel.currentText(), v)
                )
                note("Click to add a point. Drag to adjust or right-click to remove.")
                panel.addWidget(button("Reset channel", self.reset_curve))
            if cls is Group:
                row(
                    panel,
                    button("Ungroup", self.expand),
                    button("Save gizmo", self.save_gizmo),
                )
            panel.addStretch()
        self.status = QLabel()
        self.status.setWordWrap(True)
        l.addWidget(self.status)
        self.scope = Scope(self.canvas)
        mode = combo(["RGB histogram", "Waveform", "Vectorscope"])
        mode.currentTextChanged.connect(self.scope_mode)
        l.addWidget(mode)
        l.addWidget(self.scope)
        self.mem = QLabel()
        l.addWidget(self.mem)
        self.limit = QSpinBox()
        self.limit.setRange(32, 16384)
        self.limit.setSuffix(" MiB")
        self.limit.setValue(int(self.settings.value("cache", 512)))
        self.g.cache_mb = self.limit.value()
        self.limit.valueChanged.connect(self.budget)
        row(l, QLabel("RAM cache"), self.limit, button("Clear", self.g.clear_cache))
        gpu = QCheckBox("OpenCL blur")
        gpu.setEnabled(cv.ocl.haveOpenCL())
        gpu.setChecked(self.settings.value("gpu", True, type=bool) and gpu.isEnabled())
        filter_nodes.GPU_ENABLED = gpu.isChecked()
        gpu.toggled.connect(self.gpu)
        l.addWidget(gpu)
        if cv.ocl.useOpenCL():
            l.addWidget(QLabel(cv.ocl.Device_getDefault().name()))
        self.clock = QTimer(self)
        self.clock.timeout.connect(self.update_status)
        self.clock.start(500)
        l.addStretch()
        w.addDockWidget(Qt.LeftDockWidgetArea, self.dock)
        w.tabifyDockWidget(w.dock_props, self.dock)
        w.dock_props.raise_()
        menu = w.menuBar().addMenu("&Studio")
        self.menu = menu
        bar = QToolBar("Studio", w)
        self.bar = bar
        bar.setObjectName("StudioBar")
        w.addToolBar(Qt.TopToolBarArea, bar)
        for label, call, key, quick in [
            ("Studio tools", self.show, "Ctrl+Alt+T", True),
            ("A/B split", self.show_compare, "Ctrl+Alt+B", True),
            ("Viewer fullscreen", self.fullscreen, "F11", True),
            ("Group selection", self.group, "Ctrl+G", True),
            ("Ungroup", self.expand, "Ctrl+Shift+G", False),
            ("Save gizmo", self.save_gizmo, "", False),
            ("Load gizmo", self.load_gizmo, "", False),
            ("Node shortcuts", self.shortcut, "", False),
            ("Save layout", self.save_layout, "", False),
            ("Restore layout", self.restore_layout, "", False),
        ]:
            action = menu.addAction(label)
            action.triggered.connect(lambda checked=False, fn=call: self.safe(fn))
            if key:
                action.setShortcut(key)
            if quick:
                bar.addAction(action)
        self.escape = QShortcut(QKeySequence("Escape"), w)
        self.escape.setEnabled(False)
        self.escape.activated.connect(self.fullscreen)
        w.dag_view.node_double_clicked.connect(self.select)
        w.dag_view.selection_changed.connect(
            lambda ns: (
                self.select(ns[0], False)
                if len(ns) == 1 and isinstance(ns[0], tuple(STUDIO))
                else None
            )
        )
        w.setStyleSheet(
            w.styleSheet()
            + """ QDockWidget::title {padding:5px; background:#242c37; color:#d3e5f6;} QToolBar#StudioBar {spacing:4px;background:#19212b;} QToolBar#StudioBar QToolButton {padding:5px 9px;border-radius:4px;color:#a7d6ff;} QToolBar#StudioBar QToolButton:hover {background:#284e71;}"""
        )

    def safe(self, fn):
        try:
            fn()
        except Exception as exc:
            QMessageBox.warning(self.w, "Studio", str(exc))

    def budget(self, v):
        self.settings.setValue("cache", v)
        self.g.cache_mb = v
        self.g.clear_cache()

    def gpu(self, on):
        filter_nodes.GPU_ENABLED = on
        self.settings.setValue("gpu", on)
        self.g.clear_cache()
        self.w.viewer.refresh()

    def update_status(self):
        if self._shape_frame != self.g.current_frame:
            self._shape_frame = self.g.current_frame
            self.drag_vertex = None
            self.draft = None
        self.mark.setGeometry(self.canvas.rect())
        self.mark.setVisible(
            isinstance(self.active, (Tracker, RotoEngine))
            and self.canvas.active_node is self.active
        )
        self.mark.update()
        ram = getattr(self.g, "ram", None)
        if ram:
            ram.idle()
        self.mem.setText(
            f"{self.g.memory() / 1048576:.1f} MiB cached   •   {self.g.cache_hits} hits   •   {self.g.last_eval_ms:.1f} ms"
        )
        if self.active and self.g.nodes.get(self.active.name) is not self.active:
            self.select(self.g.nodes.get(self.active.name), False)

    def scope_mode(self, s):
        self.scope.mode = s
        self.scope.update()

    def show(self):
        self.dock.show()
        self.dock.raise_()

    def show_compare(self):
        if self.compare is not None:
            self.compare.raise_()
            self.compare.activateWindow()
            return
        self.compare = Comparison(self.w)
        self.compare.destroyed.connect(lambda *_: setattr(self, "compare", None))
        self.compare.show()

    def fullscreen(self):
        w = self.w
        if self.saved is None:
            self.saved = (
                w.saveState(),
                w.windowState(),
                w.menuBar().isVisible(),
                w.statusBar().isVisible(),
            )
            for d in w.findChildren(QDockWidget):
                if d != w.dock_viewer:
                    d.hide()
            for bar in w.findChildren(QToolBar):
                bar.hide()
            w.menuBar().hide()
            w.statusBar().hide()
            w.dock_viewer.show()
            w.showFullScreen()
            self.escape.setEnabled(True)
        else:
            layout, state, menu, status = self.saved
            self.saved = None
            self.escape.setEnabled(False)
            w.setWindowState(state)
            w.restoreState(layout)
            w.menuBar().setVisible(menu)
            w.statusBar().setVisible(status)
        QTimer.singleShot(50, self.canvas.fit_to_view)

    def save_layout(self):
        name, ok = QInputDialog.getText(self.w, "Save layout", "Layout name")
        if ok and name.strip():
            self.settings.setValue(
                "layout/" + name.strip().replace("/", "_"), self.w.saveState()
            )

    def restore_layout(self):
        self.settings.beginGroup("layout")
        names = self.settings.childKeys()
        self.settings.endGroup()
        if not names:
            raise ValueError("Save a layout first.")
        name, ok = QInputDialog.getItem(
            self.w, "Restore layout", "Layout", names, 0, False
        )
        if ok:
            self.w.restoreState(self.settings.value("layout/" + name))

    def shortcut(self):
        name, ok = QInputDialog.getItem(
            self.w, "Node shortcuts", "Node", sorted(NODE_REGISTRY), 0, False
        )
        if not ok:
            return
        key, ok = QInputDialog.getText(
            self.w,
            "Node shortcuts",
            "Graph key, e.g. Alt+P. Leave empty to remove.",
            text=next((k for k, v in self.keys.items() if v == name), ""),
        )
        if not ok:
            return
        seq = QKeySequence(key)
        if key and (
            seq.count() != 1
            or not seq.toString()
            or seq.toString()
            in ["Ctrl+Z", "Ctrl+Shift+Z", "Ctrl+S", "Delete", "Tab", "Esc", "F11"]
        ):
            raise ValueError("Choose a different single shortcut.")
        self.keys = {k: v for k, v in self.keys.items() if v != name}
        if key:
            self.keys[seq.toString()] = name
        self.settings.setValue("shortcuts", json.dumps(self.keys))

    def select(self, n, show=True):
        if self.active is not n:
            self.draft = None
            self.drag_vertex = None
            self.anchor = None
            self.stroke = None
            self.status.clear()
        self.active = n
        self.title.setText(n.name if n else "Studio")
        self.stack.setCurrentWidget(self.pages.get(type(n), self.pages[None]))
        if isinstance(n, RotoEngine):
            self.title.setText("Roto Engine  •  AI")
            self.roto_mode.setCurrentText(n.val("output"))
        if isinstance(n, Wheels):
            for wheel in self.wheels:
                wheel.set_rgb(n.state.get(wheel.label, [0, 0, 0]))
        elif isinstance(n, Curves):
            self.load_curve()
        elif isinstance(n, RotoPaint):
            self.tool.setCurrentText(n.val("tool"))
        if show and isinstance(n, tuple(STUDIO)):
            self.show()

    def create(self, cls):
        viewer = self.g.get_viewer()
        source = viewer.get_input(self.g.active_viewer_input) if viewer else None
        selected = self.w.dag_view.selected_nodes()
        if (
            selected
            and selected[0].NODE_CLASS not in ("Viewer", "BackdropNode", "Write")
            and not selected[0].IS_3D
        ):
            source = selected[0]
        self.g.push_undo()
        x = source.x + 190 if source else 0
        y = source.y if source else 0
        while any(
            abs(item.x - x) < 140 and abs(item.y - y) < 60
            for item in self.g.nodes.values()
        ):
            y += 88
        n = self.g.create_node(cls.NODE_CLASS, x=x, y=y, selected_node=source)
        if cls is RotoEngine:
            n.set_val("output", "Overlay")
        self.g.connect_to_viewer(n, self.g.active_viewer_input)
        self.w._on_node_opened(n)
        self.w.refresh_all()
        self.select(n)
        return n

    def adjust(self, k, v):
        if isinstance(self.active, (Curves, Wheels)):
            self.active.state[k] = copy.deepcopy(v)
            self.w.viewer.refresh()

    def reset_curve(self):
        self.g.push_undo()
        self.adjust(self.channel.currentText(), [[0, 0], [1, 1]])
        self.load_curve()

    def load_curve(self, *_):
        if not isinstance(self.active, Curves):
            return
        self.curve.points = copy.deepcopy(
            self.active.state.get(self.channel.currentText(), [[0, 0], [1, 1]])
        )
        self.curve.color = ["#eeeeee", "#ff766e", "#53dc99", "#6aacff"][
            self.channel.currentIndex()
        ]
        self.curve.update()

    def set_tool(self, *_):
        if isinstance(self.active, RotoPaint):
            self.active.set_val("tool", self.tool.currentText())
            self.w.properties.rebuild()

    def erase(self, all_strokes):
        strokes = self.active.state.get("strokes", [])
        if strokes:
            self.g.push_undo()
            if all_strokes:
                strokes.clear()
            else:
                strokes.pop()
            self.w.viewer.refresh()

    def eventFilter(self, obj, e):
        if obj == self.w.dag_view and e.type() == QEvent.KeyPress:
            key = QKeySequence(e.keyCombination()).toString()
            if key in self.keys:
                self.w.dag_view.create_node_at(self.keys[key])
                return True
        if obj != self.canvas or e.type() not in [
            QEvent.MouseButtonPress,
            QEvent.MouseMove,
            QEvent.MouseButtonRelease,
        ]:
            return False
        n = self.active
        if (
            not isinstance(n, (RotoPaint, Tracker, RotoEngine))
            or self.g.nodes.get(n.name) is not n
            or self.canvas.active_node is not n
            or self.canvas._picking_color
        ):
            return False
        buf = self.canvas.buf_a
        if buf is None:
            return False
        if e.type() == QEvent.MouseButtonPress and self.w.timeline.playing_dir:
            self.w.timeline.stop_playback()
            buf = self.canvas.buf_a
            if buf is None:
                return False
        x, y = self.canvas._widget_to_image(e.position())
        point = [float(x / max(1, buf.width - 1)), float(y / max(1, buf.height - 1))]
        if isinstance(n, RotoEngine) and self.edit(e, point, n):
            return True
        if e.type() == QEvent.MouseButtonPress and e.button() == Qt.LeftButton:
            if not all(0 <= v <= 1 for v in point):
                return False
            viewer = self.g.get_viewer()
            if viewer is None or viewer.get_input(self.g.active_viewer_input) is not n:
                self.status.setText(
                    "Connect this node directly to the active Viewer input first."
                )
                return False
            if isinstance(n, RotoEngine):
                self.g.push_undo()
                hints = n.state.setdefault(str(self.g.current_frame), [])
                hints.append([*point, not bool(e.modifiers() & Qt.ShiftModifier)])
                self.status.setText(
                    f"Frame {self.g.current_frame} • {len(hints)} hints"
                )
                self.w.viewer.refresh()
                return True
            if isinstance(n, Tracker):
                self.g.push_undo()
                n.set_val("point", point)
                n.state.clear()
                self.w.properties.rebuild()
                self.status.setText(f"Reference point  {x:.1f}, {y:.1f}")
                self.canvas.update()
                return True
            if e.modifiers() & Qt.AltModifier:
                self.anchor = point
                self.status.setText("Clone source set.")
                return True
            if n.val("tool") == "Clone" and self.anchor is None:
                self.status.setText("Alt-click to set the clone source.")
                return True
            self.g.push_undo()
            f = self.g.current_frame
            self.stroke = dict(
                points=[point],
                tool=n.val("tool"),
                color=list(n.val("color", f)),
                radius=n.val("radius", f)
                * self.g.proxy_scale
                / min(buf.width, buf.height),
                opacity=n.val("opacity", f),
                feather=n.val("feather", f),
                offset=(np.array(self.anchor or point) - point).tolist(),
                frame=f if n.val("duration") == "This frame" else None,
            )
            n.state.setdefault("strokes", []).append(self.stroke)
            self.w.viewer.refresh()
            return True
        if self.stroke is not None:
            if e.type() == QEvent.MouseMove:
                self.stroke["points"].append(point)
                self.w.viewer.refresh()
            elif e.type() == QEvent.MouseButtonRelease:
                self.stroke = None
                self.w.viewer.refresh()
            return True
        return False

    def roto_output(self, *_):
        self.g.push_undo()
        self.active.set_val("output", self.roto_mode.currentText())
        self.w.properties.rebuild()
        self.w.viewer.refresh()

    def roto_clear(self):
        self.g.push_undo()
        self.draft = None
        self.drag_vertex = None
        for k in ("keys", "generated"):
            self.active.state.get(k, {}).pop(str(self.g.current_frame), None)
        self.active.state.pop(str(self.g.current_frame), None)
        self.status.setText("Automatic foreground")
        self.w.viewer.refresh()

    def roto_track(self):
        from ..nodes.studio import follow, mono

        n = self.active
        start = self.g.current_frame
        hints = n.state.get(str(start))
        if not hints:
            raise ValueError("Click the subject first.")
        end, ok = QInputDialog.getInt(
            self.w,
            "Track hints",
            "End frame",
            min(start + 24, self.g.last_frame),
            self.g.first_frame,
            self.g.last_frame,
        )
        if not ok or start == end:
            return
        read = lambda f: mono(self.g.evaluate_node(n.get_input(0), f))
        prev = read(start)
        scale = np.maximum(np.array(prev.shape[::-1]) - 1, 1)
        pts = np.float32([h[:2] for h in hints]) * scale
        step = 1 if end > start else -1
        results = {}
        progress = QProgressDialog(
            "Tracking Roto Engine hints", "Cancel", 0, abs(end - start), self.w
        )
        progress.setWindowModality(Qt.WindowModal)
        try:
            for f in range(start + step, end + step, step):
                progress.setValue(abs(f - start) - 1)
                if progress.wasCanceled():
                    return
                if str(f) in n.state:
                    break
                cur = read(f)
                pts, valid = follow(prev, cur, pts)
                if not valid.all():
                    break
                results[str(f)] = [
                    [*xy.tolist(), h[2]] for xy, h in zip(pts / scale, hints)
                ]
                prev = cur
        finally:
            progress.close()
        if results:
            self.g.push_undo()
            n.state.update(results)
        self.status.setText(
            f"Tracked {len(results)} of {abs(end - start)} frames. Stops at existing hints or lost points."
        )

    def track(self):
        n = self.active
        g = self.g
        if n.get_input(0) is None:
            self.status.setText("Connect footage first.")
            return
        if g.current_frame >= g.last_frame:
            self.status.setText("Move before the final frame.")
            return
        last, ok = QInputDialog.getInt(
            self.w,
            "Analyze motion",
            "End frame",
            min(g.current_frame + 30, g.last_frame),
            g.current_frame + 1,
            g.last_frame,
        )
        if not ok:
            return
        start = g.current_frame
        progress = QProgressDialog(
            "Tracking features…", "Cancel", start, last + 1, self.w
        )
        progress.setWindowModality(Qt.WindowModal)
        progress.setMinimumDuration(0)

        def read(f):
            progress.setValue(f)
            QApplication.processEvents()
            if progress.wasCanceled():
                raise ValueError("Analysis cancelled.")
            buf = g.evaluate_node(n.get_input(0), f)
            if buf is None:
                raise ValueError(f"Missing frame {f}")
            return buf

        try:
            result = analyze(n, list(range(start, last + 1)), read)
            g.push_undo()
            n.state = result
            self.status.setText(
                f"{len(result['cloud'])} 3D points • {max(v['error'] for v in result['poses']):.2f} px max median error"
                if "cloud" in result
                else f"Tracked {last - start + 1} frames."
            )
            self.w.viewer.refresh()
        except Exception as exc:
            self.status.setText(str(exc))
        finally:
            progress.close()

    def bake(self):
        n = self.active
        s = n.state
        g = self.g
        if not s:
            self.status.setText("Analyze footage first.")
            return
        g.push_undo()
        if isinstance(n, CameraTracker):
            target = g.create_node("Camera3D", x=n.x + 200, y=n.y)
            target.set_val("focal", s["focal"])
            target.set_val("haperture", s["sensor"])
            for i, pose in enumerate(s["poses"]):
                for key, field in [("translate", "position"), ("rotate", "rotation")]:
                    for c, v in enumerate(pose[field]):
                        target.knob(key).set_keyframe(s["start"] + i, float(v), c)
        else:
            target = g.create_node(
                "Transform", x=n.x + 200, y=n.y, selected_node=n.get_input(0)
            )
            sign = -1 if n.val("mode") == "Stabilize" else 1
            for f, point in s["points"].items():
                for c, v in enumerate(
                    (np.array(point) - s["origin"])
                    * [g.format.width, g.format.height]
                    * sign
                ):
                    target.knob("translate").set_keyframe(int(f), float(v), c)
        self.w.refresh_all()
        self.status.setText("Created " + target.name)
        return target

    def picked(self):
        ns = self.w.dag_view.selected_nodes()
        if len(ns) == 1 and isinstance(ns[0], Group):
            return ns[0]
        if (
            isinstance(self.active, Group)
            and self.g.nodes.get(self.active.name) is self.active
        ):
            return self.active
        raise ValueError("Select a Group node.")

    def group(self):
        n = pack(self.g, self.w.dag_view.selected_nodes())
        self.w.refresh_all()
        self.select(n)

    def expand(self):
        n = unpack(self.g, self.picked())
        self.w.refresh_all()
        self.select(n, False)

    def save_gizmo(self):
        n = self.picked()
        validate(n.state)
        path, _ = QFileDialog.getSaveFileName(
            self.w, "Save gizmo", n.name + ".gizmo.json", "Node Engine (*.json)"
        )
        if path:
            Path(path).write_text(json.dumps(n.state, indent=2), encoding="utf8")

    def load_gizmo(self):
        path, _ = QFileDialog.getOpenFileName(
            self.w, "Open trusted gizmo", "", "Node Engine (*.json)"
        )
        if not path:
            return
        data = json.loads(Path(path).read_text(encoding="utf8"))
        validate(data)
        n = self.w.dag_view.create_node_at("Group")
        n.state = data
        n.INPUT_NAMES = data["ports"]
        n.inputs = {i: n.get_input(i) for i in range(len(n.INPUT_NAMES))}
        self.w.refresh_all()
        self.select(n)


def install(win):
    from PySide6.QtGui import QAction

    for action in win.findChildren(QAction):
        if action.text() in ("Undo", "Redo"):
            action.setShortcut("Ctrl+Z" if action.text() == "Undo" else "Ctrl+Shift+Z")
    win.studio = Studio(win)
    from .ram_preview import RamPreview

    win.graph.ram = RamPreview(win)
    from .roto_tools import DrawTools

    win.roto_tools = DrawTools(win.viewer)
    win.roto_tools.scrubber = win.timeline.scrubber
    win.timeline.scrubber.roto_tools = win.roto_tools
    win.timeline.scrubber.setFocusPolicy(Qt.StrongFocus)
    from .graph_tools import GraphTools
    from .local_store import Recovery, prune
    from .region import RegionTool

    win.graph_tools = GraphTools(win)
    win.region_tool = RegionTool(win)
    win.recovery = Recovery(win)

    def clear_disk():
        win.graph.ram.clear()
        future = win.graph.ram.pool.submit(prune, True)

        def report():
            if not future.done():
                QTimer.singleShot(100, win, report)
            elif future.exception():
                win.statusBar().showMessage(str(future.exception()), 8000)
            else:
                win.statusBar().showMessage("Preview disk cache cleared", 4000)

        report()

    win.studio.menu.addAction("Clear preview disk cache").triggered.connect(clear_disk)
    return win.studio
