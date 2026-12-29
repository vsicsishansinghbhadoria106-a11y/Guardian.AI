"""Offline engineering benchmark. Synthetic pixels and an untrained head, never predictions."""
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import threading
from time import perf_counter
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageStat

from guardian_ml.runtime import (UNKNOWN, cpu_session, decide, digest, image_contract, preprocess,
                                 probabilities, run_logits)


CACHE = {
    "MobileNetV3Small": ("weights_mobilenet_v3_small_224_1.0_float_no_top_v2.h5",
                         "002803a73df2ab65425267ee2082d1ec213b6aa9716f19ac1a1ed5361239c5f6"),
    "EfficientNetB0": ("efficientnetb0_notop.h5",
                       "0683edcf6151811fb3ddd6f098ac48df644d74592c4919a5acdee1c37554add2"),
}
SIZES = (160, 224)
LABELS = ("synthetic-a", "synthetic-b", "synthetic-c", UNKNOWN)
WARMUP, RUNS = 10, 100


def sample():
    """One reproducible, textured 1280 × 960 JPEG. No image files needed."""
    y, x = np.indices((960, 1280), dtype=np.uint16)
    pixels = np.stack((x, 2*y, (x//57 + y//53)*89), axis=-1).astype(np.uint8)
    noise = np.random.default_rng(2026).integers(0, 24, pixels.shape, dtype=np.uint8)
    data = BytesIO()
    Image.fromarray(pixels + noise).save(data, format="JPEG", quality=88)
    return data.getvalue()


def checked_input(jpeg, size):
    with Image.open(BytesIO(jpeg)) as img:
        if min(img.size) < size:
            raise ValueError("No retake shortcuts in benchmark")
        x = preprocess(img, size)
    stats = ImageStat.Stat(Image.fromarray(x[0].astype("uint8")).convert("L"))
    if not 45 <= stats.mean[0] <= 220 or stats.stddev[0] < 12:
        raise ValueError("Synthetic frame failed the application quality checks")
    return x


def check_cache(root):
    for filename, expected in CACHE.values():
        path = root / "models" / filename
        if (not path.is_file() or path.is_symlink() or path.stat().st_size > 24_000_000
                or digest(path.read_bytes()) != expected):
            raise ValueError("Requires the reviewed local ImageNet cache. No download attempted.")


def _build(root):
    from .india_runner import export_fp32
    from .fit import Experiment, encoder
    import tensorflow as tf

    jpeg = sample()
    for name in CACHE:
        for size in SIZES:
            folder = root / f"{name}-{size}"
            folder.mkdir()
            cfg = Experiment("crop", "synthetic timing fixture", "private benchmark only", LABELS,
                             size=size)
            with patch("socket.socket.connect", side_effect=RuntimeError("Offline benchmark only")):
                base = encoder(name, cfg)
            weights = np.random.default_rng(2026).normal(
                0, .01, (int(base.output.shape[-1]), len(LABELS))).astype("float32")
            forward = export_fp32(base, {"kernel": weights, "bias": np.zeros(len(LABELS), "float32")},
                                  cfg, folder)
            output = np.asarray(forward(checked_input(jpeg, size)))
            if output.shape != (1, len(LABELS)) or not np.isfinite(output).all():
                raise ValueError("Invalid synthetic reference")
            evidence = dict(model=digest((folder/"model.onnx").read_bytes()), jpeg=digest(jpeg),
                            reference=output.tolist(), tensorflow=tf.__version__)
            (folder/"local.json").write_text(json.dumps(evidence, allow_nan=False), encoding="utf8")
            del base, forward
            print("Temporary benchmark export", name, size, flush=True)


def parity(native, offline):
    native = np.asarray(native, dtype=np.float32)
    if native.shape != (1, len(LABELS)) or offline.shape != native.shape:
        raise ValueError("Synthetic head dimensions differ")
    error = float(np.max(np.abs(native-offline)))
    if not np.isfinite(error) or error > .001:
        raise ValueError("Synthetic FP32 parity failure")
    outcomes = [decide(probabilities(value, 1.)[0], LABELS, .75, .15) for value in (native, offline)]
    if outcomes[0] != outcomes[1]:
        raise ValueError("Inconsistent synthetic decisions")
    return error


def _measure(folder, name, size, threads):
    import onnxruntime
    import psutil

    if name not in CACHE or size not in SIZES or threads not in (1, 2):
        raise ValueError("Invalid timing setup")
    info = json.loads((folder/"local.json").read_text(encoding="utf8"))
    meta = dict(input=image_contract(size), output=dict(shape=[1, len(LABELS)]))
    jpeg = sample()
    if digest(jpeg) != info["jpeg"]:
        raise ValueError("Synthetic input changed")
    process = psutil.Process()
    rss = [process.memory_info().rss]
    stop = threading.Event()

    def monitor():
        while not stop.wait(.01):
            rss.append(process.memory_info().rss)

    def step():
        start = perf_counter()
        x = checked_input(jpeg, size)
        before = perf_counter()
        logits = run_logits(session, x, meta)
        after = perf_counter()
        decide(probabilities(logits, 1.)[0], LABELS, .75, .15)
        return (perf_counter()-start)*1000, (after-before)*1000, logits

    watcher = threading.Thread(target=monitor, daemon=True)
    watcher.start()
    try:
        start = perf_counter()
        graph = (folder/"model.onnx").read_bytes()
        if digest(graph) != info["model"]:
            raise ValueError("Changed synthetic graph")
        session = cpu_session(graph, meta, threads)
        first = step()
        cold = (perf_counter()-start)*1000
        error = parity(info["reference"], first[2])
        for _ in range(WARMUP):
            step()
        values = np.asarray([step()[:2] for _ in range(RUNS)])
    finally:
        stop.set()
        watcher.join()
    rss.append(process.memory_info().rss)
    median, high = np.percentile(values, (50, 95), axis=0)
    return dict(architecture=name, size=size, threads=threads, graph_bytes=len(graph),
                init_and_first_ms=round(cold, 2), median_ms=round(float(median[0]), 2),
                p95_ms=round(float(high[0]), 2), runtime_median_ms=round(float(median[1]), 2),
                runtime_p95_ms=round(float(high[1]), 2), warmups=WARMUP, measured=RUNS,
                sampled_peak_delta_mib=round((max(rss)-rss[0])/2**20, 2), max_abs_error=error,
                synthetic_only=True, tensorflow=info["tensorflow"], onnxruntime=onnxruntime.__version__)


def run():
    """Separate exporter and inference processes. No arbitrary model file arguments."""
    cache = Path(os.environ.get("KERAS_HOME", ".local/keras")).resolve()
    check_cache(cache)
    env = dict(os.environ, KERAS_HOME=str(cache), CUDA_VISIBLE_DEVICES="-1",
               OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", TF_NUM_INTRAOP_THREADS="2",
               TF_NUM_INTEROP_THREADS="1")
    prefix = "import sys,json;from pathlib import Path;from training.india_size_bench import "
    with TemporaryDirectory(prefix="guardian-synthetic-") as tmp:
        subprocess.run([sys.executable, "-c", prefix + "_build;_build(Path(sys.argv[1]))", tmp],
                       env=env, check=True)
        for name in CACHE:
            for size in SIZES:
                for threads in (1, 2):
                    folder = Path(tmp) / f"{name}-{size}"
                    cmd = prefix + ("_measure;print(json.dumps(_measure(Path(sys.argv[1]),"
                                    "sys.argv[2],int(sys.argv[3]),int(sys.argv[4])),allow_nan=False))")
                    subprocess.run([sys.executable, "-c", cmd, str(folder), name, str(size), str(threads)],
                                   env=env, check=True)


if __name__ == "__main__":
    run()
