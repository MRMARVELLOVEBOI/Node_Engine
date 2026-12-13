"""Local U²-Netp foreground extraction with frame-specific foreground/background hints."""

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from ..core.video_preview import live_playback, preview
from functools import lru_cache
import hashlib, threading
import cv2 as cv
import numpy as np
from ..core.image_buffer import linear_to_srgb
from ..core.knob import FloatKnob, EnumKnob, BoolKnob
from .studio import Stateful

lock = threading.Lock()
live_pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="RotoLive")
GRID = np.dstack(
    np.meshgrid(np.arange(320, dtype=np.float32), np.arange(320, dtype=np.float32))
)


@lru_cache(1)
def model_path():
    path = Path(__file__).resolve().parents[2] / "models/u2netp.onnx"
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != "309c8469258dda742793dce0ebea8e6dd393174f89934733ecc8b14c76f4ddd8"
    ):
        raise ValueError("Roto Engine model checksum mismatch")
    return path


@lru_cache(1)
def network():
    return cv.dnn.readNetFromONNX(str(model_path()))


@lru_cache(1)
def accelerator():
    from .roto_gpu import DirectML

    try:
        return DirectML(model_path())
    except Exception:
        return None


gpu_failed = False


@lru_cache(8)
def predict(raw):
    rgb = np.frombuffer(raw, np.uint8).reshape(320, 320, 3)
    x = rgb.astype(np.float32) / max(1, int(rgb.max()))
    x = (x - np.float32([0.485, 0.456, 0.406])) / np.float32([0.229, 0.224, 0.225])
    with lock:
        global gpu_failed
        tensor = np.ascontiguousarray(x.transpose(2, 0, 1)[None])
        gpu = accelerator() if not gpu_failed else None
        if gpu is not None:
            try:
                mask = gpu.run(tensor)
            except Exception:
                gpu_failed = True
        if gpu is None or gpu_failed:
            net = network()
            net.setInput(tensor)
            mask = net.forward(net.getUnconnectedOutLayersNames()[0])[0, 0].copy()
    mask -= mask.min()
    return mask / max(float(mask.max()), 0.1)


def refine(rgb, mask, hints):
    if not hints:
        return mask
    pts = [
        (int(np.clip(x * 319, 0, 319)), int(np.clip(y * 319, 0, 319)), fg)
        for x, y, fg in hints
    ]
    _, labels = cv.connectedComponents(np.uint8(mask > 0.45))
    keep = {labels[y, x] for x, y, pos in pts if pos} - {0}
    drop = {labels[y, x] for x, y, pos in pts if not pos} - {0}
    base = mask.copy()
    if keep:
        base[~np.isin(labels, list(keep))] = 0
    for idx in drop - keep:
        base[labels == idx] = 0
    seeds = np.where(base > 0.45, cv.GC_PR_FGD, cv.GC_PR_BGD).astype(np.uint8)
    for x, y, pos in pts:
        cv.circle(seeds, (x, y), 6, cv.GC_FGD if pos else cv.GC_BGD, -1)
    if np.any(seeds % 2) and np.any(seeds % 2 == 0):
        cv.grabCut(rgb, seeds, None, None, None, 2, cv.GC_INIT_WITH_MASK)
    return cv.GaussianBlur((seeds % 2).astype(np.float32), (5, 5), 0.9)


class RotoEngine(Stateful):
    NODE_CLASS = "RotoEngine"
    CATEGORY = "Draw"
    TILE_COLOR = "#167b81"

    def _setup_knobs(self):
        super()._setup_knobs()
        for k in [
            EnumKnob("output", "output", ["Cutout", "Matte", "Overlay", "Alpha"]),
            FloatKnob("threshold", "threshold", 0.5, 0.01, 0.99),
            FloatKnob("softness", "softness", 0.8, 0.01, 1.0),
            FloatKnob("feather", "feather px", 1.0, 0.0, 40.0),
            FloatKnob("expand", "expand px", 0.0, -40.0, 40.0),
            BoolKnob("invert", "invert", False),
        ]:
            self.add_knob(k)

    def is_time_dependent(self):
        return True

    def auto_mask(self, src, frame):
        # Resize RGBA before dropping alpha to avoid copying the full plate.
        rgb = np.uint8(
            np.clip(
                linear_to_srgb(
                    cv.resize(
                        src.data,
                        (320, 320),
                        interpolation=cv.INTER_LINEAR if preview() else cv.INTER_AREA,
                    )[..., :3]
                ),
                0,
                1,
            )
            * 255
        )
        raw = rgb.tobytes()
        hints = self.state.get(str(frame), [])
        if not live_playback():
            mask = predict(raw)
            if not preview():
                self._reference = (frame, rgb, mask)
                self._pending = None
            return refine(rgb, mask, hints)

        # Only keep one live request. Warp its result to the current plate
        # until a newer prediction arrives, without accumulating drift.
        pending = getattr(self, "_pending", None)
        if pending and pending[2].done():
            self._reference = (pending[0], pending[1], pending[2].result())
            self._pending = None
        ref = getattr(self, "_reference", None)
        if (
            ref is None
            or abs(frame - ref[0]) > 12
            or cv.norm(rgb, ref[1], cv.NORM_L1) / rgb.size > 32
        ):
            self._reference = (frame, rgb, predict(raw))
            self._pending = None
            return refine(rgb, self._reference[2], hints)
        if self._pending is None:
            self._pending = (frame, rgb, live_pool.submit(predict, raw))

        def gray(image):
            return cv.cvtColor(cv.resize(image, (128, 128)), cv.COLOR_RGB2GRAY)

        flow = cv.calcOpticalFlowFarneback(
            gray(rgb), gray(ref[1]), None, 0.5, 2, 15, 2, 5, 1.1, 0
        )
        field = GRID + cv.resize(flow, (320, 320)) * 2.5
        mask = cv.remap(
            ref[2], field, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
        )
        return refine(rgb, mask, hints)

    def shape(self, frame):
        k = str(frame)
        return self.state.get("keys", {}).get(k) or self.state.get("generated", {}).get(
            k
        )

    def process(self, inputs, ctx):
        from .splines import draw

        src = inputs.get(0)
        if src is None:
            return None
        get = lambda k: self.val(k, ctx.frame)
        pts = self.shape(ctx.frame)
        raw = (
            draw(pts, src.height, src.width) if pts else self.auto_mask(src, ctx.frame)
        )
        mask = np.clip(
            (raw - get("threshold")) / max(0.001, get("softness")) + 0.5, 0, 1
        )
        mask = cv.resize(mask, (src.width, src.height))
        r = round(get("expand") * ctx.proxy_scale)
        if r:
            mask = (cv.dilate if r > 0 else cv.erode)(
                mask, cv.getStructuringElement(cv.MORPH_ELLIPSE, (abs(r) * 2 + 1,) * 2)
            )
        f = get("feather") * ctx.proxy_scale
        if f > 0:
            mask = cv.GaussianBlur(mask, (0, 0), max(0.1, f))
        if get("invert"):
            mask = 1 - mask
        if preview() and get("output") == "Overlay":
            from ..core.image_buffer import ImageBuffer

            pixels = cv.cvtColor(src.data, cv.COLOR_RGBA2RGB)
            weight = cv.cvtColor(mask * 0.45, cv.COLOR_GRAY2RGB)
            pixels = cv.add(
                pixels, cv.multiply(cv.subtract((0.04, 0.9, 0.65, 0.0), pixels), weight)
            )
            return ImageBuffer(
                cv.cvtColor(pixels, cv.COLOR_RGB2RGBA), metadata=src.metadata.copy()
            )
        out = src.copy()
        a = out.data
        mode = get("output")
        if mode == "Matte":
            a[..., :3] = mask[..., None]
            a[..., 3] = 1
        elif mode == "Overlay":
            a[..., :3] += (
                (np.float32([0.04, 0.9, 0.65]) - a[..., :3]) * mask[..., None] * 0.45
            )
            a[..., 3] = 1
        else:
            if mode == "Cutout":
                a[..., :3] *= mask[..., None]
            a[..., 3] *= mask
        return out
