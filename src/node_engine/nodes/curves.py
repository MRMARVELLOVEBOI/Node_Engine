import numpy as np


def path(shape, frame):
    p = np.asarray(
        shape.get("frame_points", {}).get(str(frame), [])
        if "frame_points" in shape
        else shape.get("points", []),
        float,
    )
    kind = shape.get("tool")
    if len(p) < 3 or kind not in ("Bézier", "B-spline", "Ellipse", "Rectangle"):
        return p
    a, b, c, d = [np.roll(p, j, axis=0) for j in (1, 0, -1, -2)]
    t = np.arange(24)[:, None, None] / 24
    u = 1 - t
    if kind == "B-spline":
        result = (
            u**3 * a
            + (3 * t**3 - 6 * t * t + 4) * b
            + (-3 * t**3 + 3 * t * t + 3 * t + 1) * c
            + t**3 * d
        ) / 6
    else:
        h = np.asarray(shape.get("handles", np.zeros_like(p)))
        result = (
            u**3 * b
            + 3 * u * u * t * (b + h)
            + 3 * u * t * t * (c - np.roll(h, -1, axis=0))
            + t**3 * c
        )
    return result.transpose(1, 0, 2).reshape(-1, 2)


def geometry(shape):
    return {k: shape[k] for k in ("points", "handles", "angle") if k in shape}


def at_frame(shape, frame):
    """Evaluate in project coordinates without mutating the persisted keys."""
    keys = shape.get("shape_keys")
    if not keys:
        return shape
    times = sorted(map(int, keys))
    left = max((i for i in times if i <= frame), default=times[0])
    right = min((i for i in times if i >= frame), default=times[-1])
    a, b = keys[str(left)], keys[str(right)]
    if left == right or len(a["points"]) != len(b["points"]):
        return {**shape, **a}
    t = (frame - left) / (right - left)
    angle_a = a.get("angle", 0.0)
    angle_b = b.get("angle", 0.0)
    delta = (angle_b - angle_a + np.pi) % (2 * np.pi) - np.pi
    if abs(delta + np.pi) < 1e-9 and angle_b > angle_a:
        delta = np.pi

    def rotate(x, angle):
        c, s = np.cos(angle), np.sin(angle)
        return x @ np.array([[c, s], [-s, c]])

    result = dict(shape, angle=angle_a + t * delta)
    for field in ("points", "handles"):
        if field == "handles" and field not in a and field not in b:
            continue
        p = np.array(a.get(field, np.zeros_like(a["points"])), float)
        q = np.array(b.get(field, np.zeros_like(b["points"])), float)
        # Interpolate in a common orientation so a half-turn does not collapse the matte.
        if abs(delta) > 1e-9:
            u = p.mean(0) if field == "points" else 0
            v = q.mean(0) if field == "points" else 0
            p = rotate(p - u, t * delta) + u
            q = rotate(q - v, (t - 1) * delta) + v
        result[field] = (p + (q - p) * t).tolist()
    return result
