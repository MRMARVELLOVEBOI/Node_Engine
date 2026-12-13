"""Single-output subgraphs and reusable JSON gizmos."""

from .node import Node
from .graph import NodeGraph
from ..nodes.studio import Group
import copy


def pack(g, selection):
    if not selection or any(
        n.IS_3D or n.IS_BACKDROP or n.NODE_CLASS in ("Viewer", "Write", "Read")
        for n in selection
    ):
        raise ValueError("Select a connected set of 2D image effects.")
    names = {n.name for n in selection}
    sinks = set(names)
    ports = []
    links = []
    for n in selection:
        for slot, src in n.inputs.items():
            if not src:
                continue
            if src.name in names:
                sinks.discard(src.name)
            else:
                if src not in ports:
                    ports.append(src)
                links.append([n.name, slot, ports.index(src)])
    outgoing = [
        (n, k, up)
        for n in g.nodes.values()
        if n.name not in names
        for k, up in n.inputs.items()
        if up and up.name in names
    ]
    if len(sinks) != 1 or any(up.name not in sinks for _, _, up in outgoing):
        raise ValueError(
            "Group needs a single output. Include branches up to their merge."
        )
    if len(ports) > 9:
        raise ValueError("A group supports up to nine external inputs.")
    data = dict(
        nodes=[n.to_dict() for n in selection],
        output=sinks.pop(),
        ports=[s.name for s in ports],
        links=links,
    )
    for doc in data["nodes"]:
        doc["inputs"] = {
            slot: name if name in names else None
            for slot, name in doc["inputs"].items()
        }
    g.push_undo()
    group = g.create_node(
        "Group", x=selection[0].x, y=selection[0].y, auto_connect=False
    )
    group.state = data
    group.INPUT_NAMES = data["ports"]
    group.inputs = dict(enumerate(ports))
    for n, k, _ in outgoing:
        n.set_input(k, group)
    g.delete_nodes(list(names))
    return group


def unpack(g, node):
    if not isinstance(node, Group) or not node.state:
        raise ValueError("Choose a populated group.")
    state = node.state
    g.push_undo()
    built = {}
    x0 = state["nodes"][0]["x"]
    y0 = state["nodes"][0]["y"]
    for doc in state["nodes"]:
        n = g.create_node(
            doc["class"],
            name=doc["name"],
            x=node.x + doc["x"] - x0,
            y=node.y + doc["y"] - y0,
            auto_connect=False,
        )
        n.load_knobs_from_dict(doc)
        built[doc["name"]] = n
    for doc in state["nodes"]:
        for slot, name in doc["inputs"].items():
            if name in built:
                built[doc["name"]].set_input(int(slot), built[name])
    for name, slot, index in state["links"]:
        built[name].set_input(slot, node.get_input(index))
    for n in g.nodes.values():
        for k, up in n.inputs.items():
            if up is node:
                n.set_input(k, built[state["output"]])
    g.delete_nodes([node.name])
    return built[state["output"]]


def validate(data, depth=0):
    from ..nodes import NODE_REGISTRY

    if depth > 6 or not 0 < len(data["nodes"]) <= 200 or len(data["ports"]) > 9:
        raise ValueError("Invalid group size.")
    names = {d["name"] for d in data["nodes"]}
    if len(names) != len(data["nodes"]) or data["output"] not in names:
        raise ValueError("Invalid node names.")
    graph = NodeGraph()
    for d in data["nodes"]:
        cls = d["class"]
        if cls not in NODE_REGISTRY or cls in ["Read", "Write", "Viewer"]:
            raise ValueError("Unsupported gizmo node.")
        if cls == "Group":
            validate(d["studio"], depth + 1)
        n = graph.create_node(cls, name=d["name"], auto_connect=False)
        n.load_knobs_from_dict(d)
    for d in data["nodes"]:
        for slot, up in d["inputs"].items():
            if up in names and not graph.connect(
                graph.nodes[up], graph.nodes[d["name"]], int(slot)
            ):
                raise ValueError("Circular gizmo wiring.")
    for name, slot, port in data["links"]:
        if (
            name not in names
            or not 0 <= slot < graph.nodes[name].max_inputs()
            or not 0 <= port < len(data["ports"])
        ):
            raise ValueError("Invalid port.")
