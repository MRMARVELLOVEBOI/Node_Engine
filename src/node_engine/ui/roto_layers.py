"""Named, visible layers for vector Roto shapes."""

import copy
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDockWidget,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QInputDialog,
)

DEFAULT = [{"name": "Layer 1", "visible": True}]


def read_layers(node, shapes=None):
    shapes = shapes if shapes is not None else (node.val("shapes") or [])
    for shape in shapes:
        stack = shape.get("_roto_layers")
        if isinstance(stack, list) and stack:
            return copy.deepcopy(stack)
    names = []
    for shape in shapes:
        name = str(shape.get("layer") or "Layer 1")
        if name not in names:
            names.append(name)
    return [{"name": name, "visible": True} for name in names] or copy.deepcopy(DEFAULT)


class RotoLayerPanel:
    def __init__(self, tools):
        self.tools = tools
        self.w = tools.viewer.window()
        self.node = None
        self.memory = copy.deepcopy(DEFAULT)
        self.dock = QDockWidget("Roto Layers", self.w)
        self.dock.setObjectName("RotoLayersDock")
        body = QWidget(self.dock)
        layout = QVBoxLayout(body)
        self.list = QListWidget(body)
        self.list.setAlternatingRowColors(True)
        layout.addWidget(self.list)
        row = QHBoxLayout()
        layout.addLayout(row)
        for label, fn in [
            ("Add", self.add),
            ("Rename", self.rename),
            ("Delete", self.delete),
        ]:
            button = QPushButton(label, body)
            button.clicked.connect(fn)
            row.addWidget(button)
        self.dock.setWidget(body)
        self.w.addDockWidget(Qt.RightDockWidgetArea, self.dock)
        if hasattr(self.w, "dock_props"):
            self.w.tabifyDockWidget(self.w.dock_props, self.dock)
        self.dock.hide()
        self.list.itemChanged.connect(self.change_visibility)
        self.list.currentRowChanged.connect(self.select)

    def activate(self, node):
        if node is None:
            self.node = None
            self.dock.hide()
            return
        self.node = node
        raw = node.val("shapes") or []
        self.memory = read_layers(node, raw)
        self.refresh()
        self.dock.show()
        self.dock.raise_()

    def refresh(self, selected=None):
        if self.node is None:
            return
        if selected is None:
            selected = (
                self.list.currentItem().text()
                if self.list.currentItem()
                else self.tools.active_layer
            )
        self.memory = (
            read_layers(self.node, self.node.val("shapes") or [])
            if self.node.val("shapes")
            else self.memory
        )
        self.list.blockSignals(True)
        self.list.clear()
        row = -1
        for layer in self.memory:
            item = QListWidgetItem(layer["name"])
            item.setFlags(
                item.flags()
                | Qt.ItemIsUserCheckable
                | Qt.ItemIsSelectable
                | Qt.ItemIsEnabled
            )
            item.setCheckState(
                Qt.Checked if layer.get("visible", True) else Qt.Unchecked
            )
            self.list.addItem(item)
            if item.text() == selected:
                row = self.list.count() - 1
        self.list.setCurrentRow(max(0, row))
        self.list.blockSignals(False)
        if self.list.currentItem():
            self.tools.active_layer = self.list.currentItem().text()

    def _commit(self, shapes, layers, selected=None):
        self.tools.c.graph.push_undo()
        for shape in shapes:
            shape["_roto_layers"] = copy.deepcopy(layers)
        self.node.set_val("shapes", shapes)
        self.memory = copy.deepcopy(layers)
        self.tools.active_layer = selected or self.tools.active_layer
        self.tools.selected = -1
        self.tools.cancel()
        self.tools.c.graph.clear_cache()
        self.tools.viewer.refresh()
        self.refresh(self.tools.active_layer)

    def add(self):
        if self.node is None:
            return
        current = [x["name"] for x in self.memory]
        base = f"Layer {len(current) + 1}"
        name, ok = QInputDialog.getText(self.w, "Add Roto layer", "Name", text=base)
        name = name.strip()
        if not ok or not name:
            return
        if name in current:
            raise ValueError("Layer name already exists.")
        layers = copy.deepcopy(self.memory) + [{"name": name, "visible": True}]
        self._commit(copy.deepcopy(self.node.val("shapes") or []), layers, name)

    def rename(self):
        if self.node is None or not self.list.currentItem():
            return
        old = self.list.currentItem().text()
        name, ok = QInputDialog.getText(self.w, "Rename Roto layer", "Name", text=old)
        name = name.strip()
        if not ok or not name:
            return
        if any(x["name"] == name for x in self.memory):
            raise ValueError("Layer name already exists.")
        layers = copy.deepcopy(self.memory)
        layers[self.list.currentRow()]["name"] = name
        shapes = copy.deepcopy(self.node.val("shapes") or [])
        for shape in shapes:
            if shape.get("layer", "Layer 1") == old:
                shape["layer"] = name
        self._commit(shapes, layers, name)

    def delete(self):
        if self.node is None or not self.list.currentItem():
            return
        layers = copy.deepcopy(self.memory)
        row = self.list.currentRow()
        deleted = layers.pop(row)
        if not layers:
            layers = [{"name": "Layer 1", "visible": True}]
        target = layers[min(row, len(layers) - 1)]["name"]
        shapes = copy.deepcopy(self.node.val("shapes") or [])
        for shape in shapes:
            if shape.get("layer", "Layer 1") == deleted["name"]:
                shape["layer"] = target
        self._commit(shapes, layers, target)

    def select(self, row):
        item = self.list.item(row)
        if item:
            self.tools.active_layer = item.text()

    def change_visibility(self, item):
        if self.node is None:
            return
        self.memory = (
            read_layers(self.node, self.node.val("shapes") or [])
            if self.node.val("shapes")
            else self.memory
        )
        for layer in self.memory:
            if layer["name"] == item.text():
                layer["visible"] = item.checkState() == Qt.Checked
        shapes = copy.deepcopy(self.node.val("shapes") or [])
        if shapes:
            self._commit(shapes, self.memory, item.text())
        else:
            self.tools.c.graph.push_undo()
            self.tools.c.graph.clear_cache()
            self.tools.viewer.refresh()
