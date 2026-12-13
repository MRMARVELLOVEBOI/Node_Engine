"""Find preview frames affected by roto edits in a frame-local graph."""

import json
from ..core.graph import NodeGraph
from ..nodes.curves import at_frame


def pose(shape, frame):
    evaluated = dict(at_frame(shape, frame))
    evaluated.pop("shape_keys", None)
    if "frame_points" in evaluated:
        evaluated["points"] = evaluated.pop("frame_points").get(str(frame), [])
    return evaluated


def changed_frames(previous, current, frames, graph):
    if (
        not previous
        or previous[1] != current[1]
        or any(
            hasattr(n, "source_frames") or n.NODE_CLASS in ("FrameHold", "TimeOffset")
            for n in graph.nodes.values()
        )
    ):
        return set(frames)
    old, new = json.loads(previous[0]), json.loads(current[0])
    if old["root"] != new["root"] or len(old["nodes"]) != len(new["nodes"]):
        return set(frames)
    dirty = set()
    before = None
    for a, b in zip(old["nodes"], new["nodes"]):
        if a == b:
            continue
        if a["class"] != b["class"] or a["class"] not in ("Roto", "RotoEngine"):
            return set(frames)
        if any(
            a.get(k) != b.get(k)
            for k in a.keys() | b.keys()
            if k not in ("studio", "knobs")
        ):
            return set(frames)
        left_state, right_state = a.get("studio", {}), b.get("studio", {})
        for field in left_state.keys() | right_state.keys():
            x, y = left_state.get(field), right_state.get(field)
            if x == y:
                continue
            if field in ("keys", "generated"):
                dirty.update(
                    f for f in frames if (x or {}).get(str(f)) != (y or {}).get(str(f))
                )
            elif field.lstrip("-").isdigit():
                dirty.add(int(field))
            else:
                return set(frames)
        if a["knobs"].keys() != b["knobs"].keys():
            return set(frames)
        for name, knob in a["knobs"].items():
            if knob == b["knobs"].get(name):
                continue
            if before is None:
                before = NodeGraph()
                before.load_dict(old, False)
            left, right = before.nodes[a["name"]], graph.nodes[b["name"]]
            for f in frames:
                x, y = left.val(name, f), right.val(name, f)
                if name == "shapes":
                    x, y = ([pose(s, f) for s in items] for items in (x, y))
                if x != y:
                    dirty.add(f)
    return dirty.intersection(frames)
