"""Closed cubic splines with ordered vertices and bidirectional propagation."""

import cv2 as cv
import numpy as np


def sample(points, steps=10):
    b = np.asarray(points, np.float32)
    a, c, d = [np.roll(b, i, axis=0) for i in (1, -1, -2)]
    t = np.arange(steps, dtype=np.float32)[:, None, None] / steps
    return (
        (
            b
            + 0.5
            * t
            * ((c - a) + t * ((2 * a - 5 * b + 4 * c - d) + t * (3 * (b - c) + d - a)))
        )
        .transpose(1, 0, 2)
        .reshape(-1, 2)
    )


def outline(mask, count=32):
    contours, _ = cv.findContours(
        np.uint8(mask > 0.5), cv.RETR_EXTERNAL, cv.CHAIN_APPROX_NONE
    )
    if not contours:
        raise ValueError("No foreground. Add a keep point or draw a shape.")
    c = max(contours, key=cv.contourArea)
    if cv.contourArea(c) < 15:
        raise ValueError("Foreground is too small to trace.")
    p = np.vstack([c[:, 0], c[0, 0]])
    distance = np.r_[0, np.linalg.norm(np.diff(p, axis=0), axis=1).cumsum()]
    t = np.arange(count) * distance[-1] / count
    return np.column_stack([np.interp(t, distance, v) for v in p.T]) / np.maximum(
        1, np.array(mask.shape[::-1]) - 1
    )


def draw(points, h, w):
    matte = np.zeros((h, w), np.uint8)
    xy = np.rint(sample(points) * [w - 1, h - 1] * 16).astype(np.int32)
    cv.fillPoly(matte, [xy], 255, lineType=cv.LINE_AA, shift=4)
    return matte.astype(np.float32) / 255


def advance(previous, current, points):
    from .studio import follow

    if current.shape != previous.shape:
        raise ValueError("Input dimensions changed.")
    scale = np.array(previous.shape[::-1]) - 1
    p = np.float32(points * scale)
    q, ok = follow(previous, current, p)
    if ok.sum() < max(3, len(p) // 4):
        raise ValueError("Tracking lost. Add a locked shape closer to this frame.")
    # Interpolate unreliable motion along the closed outline.
    idx = np.flatnonzero(ok)
    delta = np.column_stack(
        [np.interp(np.arange(len(p)), idx, v, period=len(p)) for v in (q - p)[ok].T]
    )
    smooth = (np.roll(delta, -1, axis=0) + 2 * delta + np.roll(delta, 1, axis=0)) / 4
    return np.clip(points + (0.4 * delta + 0.6 * smooth) / scale, -0.5, 1.5)


def propagate(keys, start, end, read, correct=None):
    direction = 1 if end > start else -1
    anchors = (
        [start]
        + sorted(
            [int(k) for k in keys if min(start, end) < int(k) < max(start, end)],
            reverse=direction < 0,
        )
        + [end]
    )
    out = {}

    def walk(a, b):
        prev = read(a)
        pts = np.array(keys[str(a)], float)
        for f in range(a + direction_local, b + direction_local, direction_local):
            cur = read(f)
            try:
                pts = advance(prev, cur, pts)
            except ValueError as exc:
                raise ValueError(f"Frame {f}. {exc}") from exc
            if correct is not None:
                pts = correct(f, pts)
            prev = cur
            yield f, pts

    for a, b in zip(anchors, anchors[1:]):
        direction_local = direction
        if a == b:
            continue
        locked = str(b) in keys
        if locked and len(keys[str(a)]) != len(keys[str(b)]):
            raise ValueError("Use the same point count on both keys.")
        if locked and abs(a - b) == 1:
            continue
        forward = dict(walk(a, b - direction if locked else b))
        if locked:
            direction_local = -direction
            for f, back in walk(b, a + direction):
                t = (f - a) / (b - a)
                forward[f] = (1 - t) * forward[f] + t * back
        out.update({str(f): v.tolist() for f, v in forward.items()})
    return out


def correct_outline(points, mask):
    """Pull tracked points toward nearby AI edges only for a matching subject."""
    h, w = mask.shape
    source = draw(points, h, w) > 0
    labels_count, labels = cv.connectedComponents(np.uint8(mask > 0.5))
    if labels_count <= 1 or not source.any():
        return points
    hits = np.bincount(labels[source], minlength=labels_count)
    component = int(np.argmax(hits[1:])) + 1
    target = labels == component
    overlap = hits[component] / np.count_nonzero(source | target)
    if overlap < 0.48:
        return points
    contours, _ = cv.findContours(
        np.uint8(target), cv.RETR_EXTERNAL, cv.CHAIN_APPROX_NONE
    )
    boundary = max(contours, key=cv.contourArea)[:, 0]
    scale = np.array([w - 1, h - 1])
    xy = np.asarray(points) * scale
    delta = np.zeros_like(xy)
    for index, pt in enumerate(xy):
        offsets = boundary - pt
        choice = offsets[np.argmin(np.square(offsets).sum(axis=1))]
        if np.linalg.norm(choice) <= min(h, w) * 0.04:
            delta[index] = choice
    smooth = (np.roll(delta, -1, axis=0) + 2 * delta + np.roll(delta, 1, axis=0)) / 4
    proposed = points + (0.35 * delta + 0.25 * smooth) / scale
    updated = draw(proposed, h, w) > 0
    score = np.count_nonzero(updated & target) / max(
        1, np.count_nonzero(updated | target)
    )
    return proposed if score > overlap else points
