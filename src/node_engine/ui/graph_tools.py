"""Node graph organization, editable subgraphs and on-demand preview tiles."""

import copy
import json
from collections import defaultdict
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QImage, QPixmap
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QSplitter,
    QLabel,
    QPushButton,
    QDialogButtonBox,
    QColorDialog,
    QInputDialog,
    QComboBox,
    QGraphicsPixmapItem,
    QMessageBox,
    QToolButton,
    QMenu,
)
from ..core.graph import NodeGraph
from ..core.groups import validate
from ..core.video_preview import preview_scale
from .node_graph_view import NodeGraphView
from .properties_panel import PropertiesPanel


class GroupEditor(QDialog):
    def __init__(self, w, node):
        super().__init__(w)
        self.w, self.node = w, node
        self.setWindowTitle("Edit group  /  " + node.name)
        self.resize(1040, 640)
        self.g = NodeGraph()
        self.g.load_dict(
            {
                "root": w.graph.to_dict()["root"],
                "nodes": copy.deepcopy(node.state["nodes"]),
            },
            False,
        )
        self.ports = {}
        x = min(n.x for n in self.g.nodes.values()) - 235
        for i, label in enumerate(node.state["ports"]):
            port = self.g.create_node(
                "Dot", name="Input" + str(i + 1), x=x, y=i * 100, auto_connect=False
            )
            port.set_val("label", label)
            self.ports[port] = i
        by_index = {i: p for p, i in self.ports.items()}
        for name, slot, index in node.state["links"]:
            self.g.nodes[name].set_input(slot, by_index[index])
        layout = QVBoxLayout(self)
        tools = QHBoxLayout()
        layout.addLayout(tools)
        add = QPushButton("+ Add Node")
        tools.addWidget(add)
        tools.addWidget(
            QLabel(
                "Double-click a node to edit. Input dots represent external connections."
            )
        )
        tools.addStretch()
        tools.addWidget(QLabel("Output"))
        self.output = QComboBox()
        tools.addWidget(self.output)
        split = QSplitter()
        layout.addWidget(split)
        self.view = NodeGraphView(self.g, w.dag_view.prefs, self)
        self.props = PropertiesPanel(self.g, self)
        split.addWidget(self.view)
        split.addWidget(self.props)
        split.setSizes([700, 300])
        self.view.node_double_clicked.connect(
            lambda n: self.props.open_node(n) if n not in self.ports else None
        )
        self.view.graph_modified.connect(self.sync)
        self.props.knob_changed.connect(self.sync)
        add.clicked.connect(self.search)
        self.sync()
        self.output.setCurrentText(node.state["output"])
        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(lambda: w.studio.safe(self.commit))
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        QTimer.singleShot(0, self.view.frame_all)

    def search(self):
        center = self.view.viewport().rect().center()
        self.view._last_scene_pos = self.view.mapToScene(center)
        self.view.tab_popup.open_at(self.view.viewport().mapToGlobal(center))

    def sync(self):
        selected = self.output.currentText()
        self.output.clear()
        self.output.addItems(
            [
                n.name
                for n in self.g.nodes.values()
                if n not in self.ports and not n.IS_BACKDROP
            ]
        )
        self.output.setCurrentText(selected)
        self.view.viewport().update()

    def commit(self):
        if any(
            p not in self.g.nodes.values() or p.first_connected_input()
            for p in self.ports
        ):
            raise ValueError(
                "Keep external input dots in place with no incoming wires."
            )
        data = dict(
            nodes=[],
            ports=self.node.state["ports"],
            links=[],
            output=self.output.currentText(),
        )
        for n in self.g.nodes.values():
            if n in self.ports:
                continue
            doc = n.to_dict()
            for idx, source in n.inputs.items():
                if source in self.ports:
                    data["links"].append([n.name, idx, self.ports[source]])
                    doc["inputs"][str(idx)] = None
            data["nodes"].append(doc)
        validate(data)
        self.w.graph.push_undo()
        self.node.state = copy.deepcopy(data)
        self.w.refresh_all()
        self.accept()


def thumbnail(snapshot, name):
    g = NodeGraph()
    g.load_dict(json.loads(snapshot), False)
    with preview_scale(min(1, 192 / max(1, g.format.width))):
        b = g.evaluate_node(g.nodes[name], g.current_frame)
    if b is None:
        return
    scale = min(128 / b.width, 72 / b.height)
    b = b.resized(max(1, round(b.width * scale)), max(1, round(b.height * scale)))
    return b.to_display_uint8("rgb", 1.0, 1.0, True).copy()


class GraphTools:
    def __init__(self, w):
        self.w = w
        self.g = w.graph
        self.view = w.dag_view
        self.enabled = set()
        self.tiles = {}
        self.pending = None
        self.button = QToolButton(w.dock_dag)
        self.button.setText("Tools")
        self.button.setPopupMode(QToolButton.InstantPopup)
        menu = QMenu(self.button)
        self.button.setMenu(menu)
        self.button.setStyleSheet(w.add_node_button.styleSheet())
        self.button.adjustSize()
        self.button.move(w.add_node_button.geometry().right() + 6, 3)
        self.button.show()
        for label, fn, shortcut in [
            ("Backdrop around selection", self.make_backdrop, "Ctrl+Alt+D"),
            ("Rename selected backdrop…", self.rename_backdrop, ""),
            ("AI name selected backdrop", self.auto_name_backdrop, ""),
            ("Backdrop colour…", self.colour, ""),
            ("Auto layout graph", self.auto_layout, "Ctrl+Alt+L"),
            ("Group selection", w.studio.group, ""),
            ("Edit group…", lambda: self.edit(w.studio.picked()), ""),
            ("Ungroup", w.studio.expand, ""),
            ("Toggle node thumbnails", self.toggle, "Ctrl+Alt+P"),
        ]:
            action = menu.addAction(label)
            if shortcut:
                action.setShortcut(shortcut)
                w.addAction(action)
            action.triggered.connect(lambda checked=False, call=fn: w.studio.safe(call))
        self.view.node_double_clicked.connect(self.open_group)
        self.timer = QTimer(w)
        self.timer.timeout.connect(self.update)
        self.timer.start(400)

    def open_group(self, n):
        if n.NODE_CLASS == "Group" and n.state:
            self.w.studio.safe(lambda: self.edit(n))

    def edit(self, n):
        if not n.state:
            raise ValueError("Group some effects first.")
        dialog = GroupEditor(self.w, n)
        dialog.exec()
        dialog.deleteLater()

    def make_backdrop(self):
        nodes = self.view.selected_nodes()
        if not nodes:
            raise ValueError("Select nodes to surround.")
        self.surround(nodes, self._unique_backdrop_name(self._workflow_name(nodes)))

    @staticmethod
    def _workflow_name(nodes):
        classes = {node.NODE_CLASS for node in nodes}
        categories = {node.CATEGORY for node in nodes}
        if "Write" in classes:
            return "Render Output"
        if "Merge2" in classes:
            if classes & {"Roto", "RotoPaint", "RotoEngine"}:
                return "Roto Composite"
            if classes & {"Keyer", "ScreenKeyer"}:
                return "Key & Composite"
            if categories & {"Color", "Filter"}:
                return "Color Composite"
            return "Final Composite"
        if classes & {"Roto", "RotoPaint", "RotoEngine"}:
            return "Roto & Paint"
        if classes & {"Keyer", "ScreenKeyer"}:
            return "Keying"
        if "Color" in categories:
            return "Color Grade"
        if "Filter" in categories:
            return "Image Cleanup"
        if "3D" in categories:
            return "3D Scene"
        if "Transform" in categories:
            return "Transform & Reframe"
        if "Time" in categories:
            return "Time Effects"
        if classes and classes <= {"Read", "Viewer"}:
            return "Footage Input"
        if "Draw" in categories:
            return "Image Generation"
        category = next(
            (node.CATEGORY for node in nodes if node.CATEGORY != "Other"), None
        )
        return f"{category} Workflow" if category else "Node Workflow"

    def _unique_backdrop_name(self, base, occupied=None):
        if occupied is None:
            occupied = {
                str(node.val("label") or "").strip().casefold()
                for node in self.g.nodes.values()
                if node.IS_BACKDROP
            }
        candidate = base
        suffix = 2
        while candidate.casefold() in occupied:
            candidate = f"{base} {suffix}"
            suffix += 1
        return candidate

    def auto_name_backdrop(self):
        backdrops = [n for n in self.view.selected_nodes() if n.IS_BACKDROP]
        if not backdrops:
            raise ValueError("Select a backdrop first.")
        selected = set(backdrops)
        occupied = {
            str(n.val("label") or "").strip().casefold()
            for n in self.g.nodes.values()
            if n.IS_BACKDROP and n not in selected
        }
        self.g.push_undo()
        for backdrop in backdrops:
            x0, y0 = backdrop.x, backdrop.y
            x1, y1 = x0 + backdrop.width, y0 + backdrop.height
            contents = [
                node
                for node in self.g.nodes.values()
                if node is not backdrop
                and not node.IS_BACKDROP
                and x0 <= node.x + node.width / 2 <= x1
                and y0 <= node.y + node.height / 2 <= y1
            ]
            name = self._unique_backdrop_name(self._workflow_name(contents), occupied)
            backdrop.set_val("label", name)
            occupied.add(name.casefold())
        self.view.rebuild()

    def surround(self, nodes, label):
        self.g.push_undo()
        x = min(n.x for n in nodes) - 36
        y = min(n.y for n in nodes) - 64
        bd = self.g.create_node("BackdropNode", x=x, y=y, auto_connect=False)
        bd.width = max(n.x + n.width for n in nodes) + 36 - x
        bd.height = (
            max(n.y + n.height + (74 if n.name in self.enabled else 0) for n in nodes)
            + 36
            - y
        )
        bd.set_val("label", label)
        self.view.rebuild()
        self.view.dag_scene.clearSelection()
        self.view.node_items[bd.name].setSelected(True)
        return bd

    def colour(self):
        nodes = [n for n in self.view.selected_nodes() if n.IS_BACKDROP]
        if not nodes:
            raise ValueError("Select a backdrop first.")
        color = QColorDialog.getColor(QColor(nodes[0].tile_color), self.w)
        if color.isValid():
            self.g.push_undo()
            for node in nodes:
                node.tile_color = color.name()
                node.set_val("bdcolor", list(color.getRgbF()))
            self.view.viewport().update()

    def rename_backdrop(self):
        nodes = [n for n in self.view.selected_nodes() if n.IS_BACKDROP]
        if not nodes:
            raise ValueError("Select a backdrop first.")
        label, ok = QInputDialog.getText(
            self.w, "Rename backdrop", "Title", text=str(nodes[0].val("label") or "")
        )
        if ok:
            self.g.push_undo()
            for node in nodes:
                node.set_val("label", label)
            self.view.rebuild()

    def auto_layout(self):
        nodes = [n for n in self.g.topological_order() if not n.IS_BACKDROP]
        if not nodes:
            return
        backdrops = [n for n in self.g.nodes.values() if n.IS_BACKDROP]
        members = {}
        for bd in backdrops:
            rect = (bd.x, bd.y, bd.x + bd.width, bd.y + bd.height)
            members[bd] = [
                n
                for n in nodes
                if rect[0] <= n.x + n.width / 2 <= rect[2]
                and rect[1] <= n.y + n.height / 2 <= rect[3]
            ]
        ranks = {}
        for node in nodes:
            upstream = [ranks[n] for n in node.inputs.values() if n in ranks]
            ranks[node] = max(upstream, default=-1) + 1 if upstream else 0
        columns = defaultdict(list)
        for node in nodes:
            columns[ranks[node]].append(node)
        left = min(n.x for n in nodes)
        top = min(n.y for n in nodes)
        self.g.push_undo()
        for rank, column in columns.items():
            column.sort(key=lambda n: (n.y, n.name))
            y = top
            for node in column:
                node.x = left + rank * 270
                node.y = y
                y += max(110, node.height + 42)
        for bd, contained in members.items():
            if contained:
                bd.x = min(n.x for n in contained) - 34
                bd.y = min(n.y for n in contained) - 62
                bd.width = max(n.x + n.width for n in contained) + 34 - bd.x
                bd.height = max(n.y + n.height for n in contained) + 34 - bd.y
        self.view.rebuild()
        self.view.frame_all()
        self.w.statusBar().showMessage("Node graph arranged left to right", 4000)

    def toggle(self):
        names = {
            n.name
            for n in self.view.selected_nodes()
            if not n.IS_BACKDROP and n.NODE_CLASS not in ("Dot", "Write")
        }
        if not names:
            raise ValueError("Select image nodes first.")
        self.enabled.symmetric_difference_update(names)
        self.update()

    def update(self):
        if self.w.timeline.playing_dir:
            return
        self.enabled.intersection_update(self.view.node_items)
        for name, (parent, tile, key) in list(self.tiles.items()):
            if self.view.node_items.get(name) is not parent or name not in self.enabled:
                if self.view.node_items.get(name) is parent:
                    tile.setParentItem(None)
                    self.view.dag_scene.removeItem(tile)
                del self.tiles[name]
        if not self.enabled:
            return
        snapshot = json.dumps(self.g.to_dict(), sort_keys=True)
        if self.pending:
            name, key, future = self.pending
            if not future.done():
                return
            self.pending = None
            if name in self.enabled and key == snapshot:
                parent = self.view.node_items[name]
                tile = (
                    self.tiles[name][1]
                    if name in self.tiles
                    else QGraphicsPixmapItem(parent)
                )
                self.tiles[name] = (parent, tile, key)
                tile.setAcceptedMouseButtons(Qt.NoButton)
                try:
                    pixels = future.result()
                    if pixels is not None:
                        h, w, c = pixels.shape
                        img = QImage(
                            pixels.data,
                            w,
                            h,
                            pixels.strides[0],
                            QImage.Format_RGBA8888 if c == 4 else QImage.Format_RGB888,
                        )
                        tile.setPixmap(QPixmap.fromImage(img.copy()))
                        tile.setPos((parent.node.width - w) / 2, parent.node.height + 2)
                    else:
                        tile.setPixmap(QPixmap())
                except Exception as exc:
                    tile.setPixmap(QPixmap())
                    self.w.statusBar().showMessage(str(exc), 5000)
        for name in sorted(self.enabled):
            if name not in self.tiles or self.tiles[name][2] != snapshot:
                self.pending = (
                    name,
                    snapshot,
                    self.g.ram.pool.submit(thumbnail, snapshot, name),
                )
                break
