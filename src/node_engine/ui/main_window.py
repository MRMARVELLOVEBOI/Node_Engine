"Main Node Engine desktop application window with dockable Nuke workspaces, Node Toolbar, and Render engine."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
import os
import tempfile
from typing import Optional
from PySide6.QtCore import Qt, QObject, QEvent
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer
from PySide6.QtGui import QAction
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import QComboBox
from PySide6.QtWidgets import QDialog
from PySide6.QtWidgets import QDialogButtonBox
from PySide6.QtWidgets import QDockWidget
from PySide6.QtWidgets import QFileDialog
from PySide6.QtWidgets import QFormLayout
from PySide6.QtWidgets import QMainWindow
from PySide6.QtWidgets import QMenu
from PySide6.QtWidgets import QMessageBox
from PySide6.QtWidgets import QProgressDialog
from PySide6.QtWidgets import QSpinBox
from PySide6.QtWidgets import QTabWidget
from PySide6.QtWidgets import QToolBar
from PySide6.QtWidgets import QToolButton
from node_engine import __version__
from node_engine.core.graph import NodeGraph
from node_engine.core.image_buffer import STANDARD_FORMATS
from node_engine.core.media_io import encode_video_from_frames
from node_engine.core.media_io import resolve_sequence_path
from node_engine.core.node import Node
from node_engine.core.preferences import GraphPreferences
from node_engine.nodes import CATEGORY_COLORS
from node_engine.nodes import CATEGORY_NODES
from node_engine.nodes import CATEGORY_ORDER
from node_engine.nodes.io_nodes import WriteNode
from node_engine.ui.curve_dope_widget import CurveDopeWidget
from node_engine.ui.node_graph_view import NodeGraphView
from node_engine.ui.preferences_dialog import PreferencesDialog
from node_engine.ui.properties_panel import PropertiesPanel
from node_engine.ui.script_editor import ScriptEditorWidget
from node_engine.ui.theme import get_app_icon
from node_engine.ui.theme import make_category_icon
from node_engine.ui.theme import make_tool_icon
from node_engine.ui.timeline_widget import TimelineWidget
from node_engine.ui.viewer_widget import ViewerWidget


class GraphTabFilter(QObject):
    def eventFilter(self, obj, event):
        if (
            event.type() != QEvent.KeyPress
            or event.key() != Qt.Key_Tab
            or event.modifiers() != Qt.NoModifier
        ):
            return False
        win = self.parent()
        view = win.dag_view
        viewport = view.viewport()
        if (
            not view.isVisible()
            or QApplication.activePopupWidget()
            or QApplication.activeModalWidget()
            or view.tab_popup.isVisible()
        ):
            return False
        if obj not in (view, viewport, win.add_node_button):
            if not viewport.underMouse() or obj != QApplication.focusWidget():
                return False
            if (
                obj.window() != win
                or obj.inputMethodHints()
                or obj.testAttribute(Qt.WA_InputMethodEnabled)
            ):
                return False
        if not event.isAutoRepeat():
            pos = viewport.mapFromGlobal(QCursor.pos())
            if not viewport.rect().contains(pos):
                pos = viewport.rect().center()
            view.setFocus()
            win._open_node_picker(graph_pos=pos)
        event.accept()
        return True


class ProjectSettingsDialog(QDialog):
    "Nuke Project Settings (S) dialog: frame range, fps, and root format."

    @_original(46)
    def __init__(self, graph: NodeGraph, parent=None) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    def apply(self) -> None:
        self.graph.first_frame = self.sp_first.value()
        self.graph.last_frame = max(self.graph.first_frame + 1, self.sp_last.value())
        self.graph.fps = float(self.sp_fps.value())
        self.graph.format = STANDARD_FORMATS[self.cb_fmt.currentText()]


class NukeMainWindow(QMainWindow):
    "Native PySide6 Node Engine desktop compositor window."

    @_original(88)
    def __init__(self) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(121)
    def showEvent(self, event) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    def _setup_docks(self) -> None:
        from PySide6.QtWidgets import QScrollArea, QFrame, QSizePolicy

        layout = self.viewer.layout()
        toolbar = layout.takeAt(0).widget()
        scroll = QScrollArea(self.viewer)
        scroll.setObjectName("ViewerToolbarScroll")
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidgetResizable(True)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setWidget(toolbar)
        scroll.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)

        def fit_toolbar():
            height = toolbar.minimumSizeHint().height()
            if scroll.width() < toolbar.minimumSizeHint().width():
                height += scroll.horizontalScrollBar().sizeHint().height()
            scroll.setFixedHeight(height)

        scroll.horizontalScrollBar().rangeChanged.connect(lambda *_: fit_toolbar())
        layout.insertWidget(0, scroll)
        fit_toolbar()
        self.dock_viewer = QDockWidget("Viewer1", self)
        self.dock_viewer.setObjectName("ViewerDock")
        self.dock_viewer.setWidget(self.viewer)
        self.dock_timeline = QDockWidget("Timeline", self)
        self.dock_timeline.setObjectName("TimelineDock")
        self.dock_timeline.setWidget(self.timeline)
        self.dock_timeline.setMaximumHeight(92)
        self.dock_dag = QDockWidget("Node Graph", self)
        self.dock_dag.setObjectName("NodeGraphDock")
        self.dock_dag.setWidget(self.dag_view)
        # Keep the native title bar so docking and dragging still work.
        self.add_node_button = QToolButton(self.dock_dag)
        self.add_node_button.setText("+ Add Node")
        self.add_node_button.setToolTip("Search and add a node (Tab)")
        self.add_node_button.setStyleSheet(
            "QToolButton { background: #334458; color: #edf5ff; border: 1px solid #47617c;"
            " border-radius: 3px; padding: 1px 7px; }"
            "QToolButton:hover { background: #416388; }"
        )
        self.add_node_button.adjustSize()
        self.add_node_button.move(
            self.dock_dag.fontMetrics().horizontalAdvance(self.dock_dag.windowTitle())
            + 22,
            3,
        )
        self.add_node_button.clicked.connect(self._open_node_picker)
        self.graph_tab_filter = GraphTabFilter(self)
        QApplication.instance().installEventFilter(self.graph_tab_filter)
        self.dock_curves = QDockWidget("Curve / Dope", self)
        self.dock_curves.setObjectName("CurveDopeDock")
        self.dock_curves.setWidget(self.curve_dope)
        self.dock_script = QDockWidget("Script Editor", self)
        self.dock_script.setObjectName("ScriptEditorDock")
        self.dock_script.setWidget(self.script_editor)
        self.dock_props = QDockWidget("Properties", self)
        self.dock_props.setObjectName("PropertiesDock")
        self.dock_props.setWidget(self.properties)
        self.dock_props.setMinimumWidth(270)
        self.setCentralWidget(None)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.dock_props)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.dock_viewer)
        self.splitDockWidget(self.dock_props, self.dock_dag, Qt.Orientation.Vertical)
        self.splitDockWidget(
            self.dock_viewer, self.dock_timeline, Qt.Orientation.Vertical
        )
        self.tabifyDockWidget(self.dock_props, self.dock_curves)
        self.tabifyDockWidget(self.dock_props, self.dock_script)
        self.dock_props.raise_()
        self.dock_dag.raise_()

    def _open_node_picker(self, checked=False, *, graph_pos=None):
        view = self.dag_view
        button = self.add_node_button
        popup = view.tab_popup
        if graph_pos is None:
            graph_pos = view.viewport().rect().center()
            pos = button.mapToGlobal(button.rect().bottomLeft())
        else:
            pos = view.viewport().mapToGlobal(graph_pos)
        view._last_scene_pos = view.mapToScene(graph_pos)
        bounds = (QApplication.screenAt(pos) or button.screen()).availableGeometry()
        pos.setX(max(bounds.left(), min(pos.x(), bounds.right() - popup.width())))
        pos.setY(max(bounds.top(), min(pos.y() + 2, bounds.bottom() - popup.height())))
        popup.open_at(pos)

    @_original(166)
    def _setup_main_toolbar(self) -> None:
        "UE5-style top editor toolbar for quick Save, Undo/Redo, Play, Render, Preferences, and Workspaces."
        raise NotImplementedError

    @_original(197)
    def _setup_node_toolbar(self) -> None:
        raise NotImplementedError

    @_original(220)
    def _setup_menus(self) -> None:
        raise NotImplementedError

    def _wire_signals(self) -> None:
        self.dag_view.node_double_clicked.connect(self._on_node_opened)
        self.dag_view.selection_changed.connect(self._on_selection_changed)
        self.dag_view.graph_modified.connect(self.refresh_all)
        self.dag_view.pipes_rewired.connect(self._on_pipes_rewired)
        self.properties.knob_changed.connect(self.refresh_all)
        self.properties.render_requested.connect(self.render_write_node)
        self.properties.pick_color_requested.connect(self._on_pick_color_requested)
        self.viewer.knob_edited.connect(self._on_viewer_knob_edited)
        self.viewer.proxy_changed.connect(self.refresh_all)
        self.timeline.frame_changed.connect(self._on_frame_changed)
        self.script_editor.executed.connect(self._on_script_executed)

    def _on_node_opened(self, node: Node) -> None:
        if node.NODE_CLASS == "Viewer":
            self.graph.active_viewer_name = node.name
            self.dock_viewer.setWindowTitle(node.name)
            self.viewer.refresh()
        self.properties.open_node(node)
        self.viewer.set_active_node(node)

    @_original(307)
    def _on_pick_color_requested(self, node: Node, knob) -> None:
        raise NotImplementedError

    def _on_selection_changed(self, nodes: list[Node]) -> None:
        if nodes:
            self.viewer.set_active_node(nodes[0])
        self.timeline.scrubber.update()
        self.curve_dope.refresh()

    def _on_viewer_knob_edited(self) -> None:
        self.properties.rebuild()
        self.refresh_all()

    def _on_frame_changed(self, _frame: int) -> None:
        from ..core.video_preview import preview_scale

        canvas = self.viewer.canvas_2d
        old = getattr(canvas, "play_ratio", 1.0)
        scale = self.graph.proxy_scale
        if self.timeline.playing_dir and not self.viewer.btn_3d.isChecked():
            source = canvas.buf_a
            width = (
                source.width * old / scale
                if source is not None
                else self.graph.format.width
            )
            target = min(scale, 960 / max(1, width), 960 / self.graph.format.width)
            ram = getattr(self.graph, "ram", None)
            cached = ram.read(_frame) if ram else None
            if cached is not None:
                target = ram.scale
            elif ram and ram.timer.isActive():
                target = min(ram.scale, 640 / max(1, width))
            canvas.play_ratio = scale / target
            canvas.zoom *= canvas.play_ratio / old
            with preview_scale(target, live=bool(ram and ram.timer.isActive())):
                if cached is not None:
                    canvas.set_buffers(cached, None)
                else:
                    self.viewer.refresh()
            if _frame % 6 == 0:
                self._update_status()
            return
        canvas.play_ratio = 1.0
        canvas.zoom /= old
        self.viewer.refresh()
        self.curve_dope.refresh()
        self._update_status()

    def _on_script_executed(self) -> None:
        self.dag_view.rebuild()
        self.properties.rebuild()
        self.refresh_all()

    def refresh_all(self) -> None:
        self.dag_view.rebuild()
        self.viewer.refresh()
        self.timeline.scrubber.update()
        self.curve_dope.refresh()
        self._update_status()

    def _on_pipes_rewired(self) -> None:
        "Refresh Viewer & status after in-place shake disconnect without rebuilding DAG items mid-drag."
        self.viewer.refresh()
        self.timeline.scrubber.update()
        self.curve_dope.refresh()
        self._update_status()
        self.statusBar().showMessage(
            "Shaken node disconnected from pipe (Ctrl+Z to undo)", 3000
        )

    @_original(359)
    def _update_status(self) -> None:
        raise NotImplementedError

    @_original(367)
    def build_starter_comp(self) -> None:
        "Build a clean, immediate starter compositing graph (Left-to-Right Unreal Blueprint layout)."
        raise NotImplementedError

    def apply_workspace(self, name: str) -> None:
        self.dock_viewer.show()
        self.dock_dag.show()
        self.dock_props.show()
        self.dock_timeline.show()
        self.dock_curves.show()
        self.dock_script.show()
        if name == "Large Node Graph":
            self.dock_dag.raise_()
            self.resizeDocks(
                [self.dock_props, self.dock_dag], [240, 620], Qt.Orientation.Vertical
            )
            self.resizeDocks(
                [self.dock_viewer, self.dock_timeline],
                [760, 82],
                Qt.Orientation.Vertical,
            )
            self.resizeDocks(
                [self.dock_props, self.dock_viewer],
                [760, 720],
                Qt.Orientation.Horizontal,
            )
            self.viewer.btn_3d.setChecked(False)
            return None
        if name == "Large Viewer":
            self.resizeDocks(
                [self.dock_props, self.dock_dag], [420, 440], Qt.Orientation.Vertical
            )
            self.resizeDocks(
                [self.dock_viewer, self.dock_timeline],
                [760, 82],
                Qt.Orientation.Vertical,
            )
            self.resizeDocks(
                [self.dock_props, self.dock_viewer],
                [460, 1020],
                Qt.Orientation.Horizontal,
            )
            self.viewer.btn_3d.setChecked(False)
            return None
        if name == "3D":
            self.viewer.btn_3d.setChecked(True)
            self.dock_dag.raise_()
            self.resizeDocks(
                [self.dock_props, self.dock_dag], [400, 460], Qt.Orientation.Vertical
            )
            self.resizeDocks(
                [self.dock_viewer, self.dock_timeline],
                [760, 82],
                Qt.Orientation.Vertical,
            )
            self.resizeDocks(
                [self.dock_props, self.dock_viewer],
                [680, 800],
                Qt.Orientation.Horizontal,
            )
            return None
        if name == "Scripting":
            self.dock_script.raise_()
            self.resizeDocks(
                [self.dock_script, self.dock_dag], [520, 340], Qt.Orientation.Vertical
            )
            self.resizeDocks(
                [self.dock_viewer, self.dock_timeline],
                [760, 82],
                Qt.Orientation.Vertical,
            )
            self.resizeDocks(
                [self.dock_props, self.dock_viewer],
                [720, 760],
                Qt.Orientation.Horizontal,
            )
            return None
        self.viewer.btn_3d.setChecked(False)
        self.dock_props.raise_()
        self.dock_dag.raise_()
        self.resizeDocks(
            [self.dock_props, self.dock_dag], [420, 440], Qt.Orientation.Vertical
        )
        self.resizeDocks(
            [self.dock_viewer, self.dock_timeline], [760, 82], Qt.Orientation.Vertical
        )
        self.resizeDocks(
            [self.dock_props, self.dock_viewer], [700, 780], Qt.Orientation.Horizontal
        )

    def new_comp(self) -> None:
        self.graph.push_undo()
        self.graph.clear()
        self.graph.create_node("Viewer", x=0, y=120, auto_connect=False)
        self.current_file = None
        self.properties.clear_all()
        self.timeline.sync_from_graph()
        self.refresh_all()

    def open_script(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Node Engine Project",
            self.current_file or "",
            "Node Engine Projects (*.ne);;Legacy JSON Projects (*.json *.nrea);;Nuke Scripts (*.nk);;All Files (*.*)",
        )
        if not path:
            return
        try:
            self.timeline.stop_playback()
            self.graph.load_project(path)
            self.current_file = path
            self.setWindowTitle(f"Node Engine {__version__} — {os.path.basename(path)}")
            self.properties.clear_all()
            self.timeline.sync_from_graph()
            self.refresh_all()
            self.dag_view.frame_all()
        except Exception as exc:
            QMessageBox.critical(self, "Open Failed", f"Could not load project:\n{exc}")

    def save_script(self) -> None:
        if not self.current_file:
            self.save_script_as()
            return None
        self._write_script(self.current_file)

    def save_script_as(self) -> None:
        filters = (
            "Node Engine Project (*.ne);;"
            "Legacy JSON Project (*.json);;"
            "Nuke Script (*.nk)"
        )
        default_filter = "Node Engine Project (*.ne)"
        suggestion = self.current_file or "Untitled.ne"
        path, selected_filter = QFileDialog.getSaveFileName(
            self, "Save Node Engine Project", suggestion, filters, default_filter
        )
        if not path:
            return
        if not os.path.splitext(path)[1]:
            selected_filter = selected_filter or default_filter
            extension = (
                ".nk"
                if selected_filter.startswith("Nuke")
                else ".json"
                if selected_filter.startswith("Legacy")
                else ".ne"
            )
            path += extension
        self._write_script(path)

    def _write_script(self, path: str) -> None:
        try:
            self.graph.save_project(path)
            self.current_file = path
            self.setWindowTitle(f"Node Engine {__version__} — {os.path.basename(path)}")
            self.statusBar().showMessage(f"Saved: {path}", 4000)
        except Exception as exc:
            QMessageBox.critical(self, "Save Failed", f"Could not save project:\n{exc}")

    def import_media(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Import Footage / Image",
            "",
            "Media (*.png *.exr *.jpg *.jpeg *.tiff *.mp4 *.mov *.avi);;All (*.*)",
        )
        if not path:
            return None
        from ..core.media_io import probe_media_info, VIDEO_EXTS

        self.timeline.stop_playback()
        first_clip = not any(
            n.NODE_CLASS == "Read" and n.val("file") for n in self.graph.nodes.values()
        )
        node = self.dag_view.create_node_at("Read")
        node.set_val("file", path)
        if os.path.splitext(path)[1].lower() in VIDEO_EXTS:
            first, last, fps = probe_media_info(path)
            if last >= first:
                node.set_val("first", first)
                node.set_val("last", last)
                if first_clip and (
                    self.graph.first_frame,
                    self.graph.last_frame,
                    self.graph.fps,
                ) == (1, 100, 24.0):
                    self.graph.first_frame = first
                    self.graph.last_frame = last
                    if fps > 0:
                        self.graph.fps = float(fps)
                    self.timeline.sync_from_graph()
        self.properties.open_node(node)
        self.graph.connect_to_viewer(node, 0)
        self.refresh_all()

    def open_project_settings(self) -> None:
        dlg = ProjectSettingsDialog(self.graph, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            dlg.apply()
            self.timeline.sync_from_graph()
            self.graph.clear_cache()
            self.refresh_all()
            return None

    def open_preferences(self) -> None:
        dlg = PreferencesDialog(
            self.prefs, on_live_apply=self.dag_view.apply_preferences, parent=self
        )
        dlg.exec()

    def _history(self, redo):
        tools = getattr(self, "roto_tools", None)
        if tools and tools.history(redo):
            return
        active = self.viewer.canvas_2d.active_node
        selected = tools.selected if tools else -1
        if not (self.graph.redo() if redo else self.graph.undo()):
            return
        self.properties.rebuild()
        self.timeline.sync_from_graph()
        self.refresh_all()
        node = self.graph.nodes.get(active.name) if active else None
        self.viewer.set_active_node(node)
        if tools and tools.node:
            tools.selected = min(selected, len(tools.shapes()) - 1)
            tools.c.update()
        if hasattr(self, "studio"):
            self.studio.select(node, False)

    def _undo(self):
        self._history(False)

    def _redo(self):
        self._history(True)

    def _clear_cache(self) -> None:
        self.graph.clear_cache()
        self.refresh_all()

    @_original(537)
    def render_selected_write(self) -> None:
        raise NotImplementedError

    @_original(548)
    def render_write_node(self, write_node: WriteNode) -> None:
        raise NotImplementedError

    @_original(615)
    def _show_help(self) -> None:
        raise NotImplementedError
