"""Local DirectML inference. A single session is shared under the predictor lock."""

import time
import os
import sys
from pathlib import Path
import numpy as np


class DirectML:
    def __init__(self, path):
        folder = str(Path(__file__).resolve().parents[2] / "gpu")
        if folder not in sys.path:
            sys.path.append(folder)
        import onnxruntime as ort

        options = ort.SessionOptions()
        options.enable_mem_pattern = False
        options.intra_op_num_threads = 1
        options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        requested = os.getenv("NODE_ENGINE_DML_DEVICE")
        choices = [int(requested)] if requested else [0, 1]
        best = None
        sample = np.zeros((1, 3, 320, 320), np.float32)
        for device in choices:
            try:
                self.session = ort.InferenceSession(
                    str(path),
                    options,
                    providers=[
                        ("DmlExecutionProvider", {"device_id": device}),
                        "CPUExecutionProvider",
                    ],
                )
                if "DmlExecutionProvider" not in self.session.get_providers():
                    continue
                self.session.disable_fallback()
                self.input = self.session.get_inputs()[0].name
                self.output = self.session.get_outputs()[0].name
                self.run(sample)
                start = time.perf_counter()
                for _ in range(3):
                    self.run(sample)
                elapsed = (time.perf_counter() - start) / 3
                if best is None or elapsed < best[0]:
                    best = elapsed, device, self.session
            except Exception:
                continue
        if best is None:
            raise RuntimeError("DirectML unavailable")
        self.latency, self.device, self.session = best

    def run(self, x):
        return self.session.run([self.output], {self.input: x})[0][0, 0].copy()
