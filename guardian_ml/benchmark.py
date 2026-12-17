"""Benchmark only a locally produced research candidate. Does not publish results or install models."""
import argparse
import json
from pathlib import Path
import platform
import threading
from time import perf_counter

import numpy as np
from PIL import Image
from .runtime import (MAX_MODEL, cpu_session, decide, digest, preprocess, probabilities,
                      read_bounded, require, run_logits, validate_labels, validate_manifest)


def benchmark(folder, photo, threads=1, repeats=30):
    import psutil
    import onnxruntime
    require(repeats >= 1, "repeats")
    process = psutil.Process()
    rss = [process.memory_info().rss]
    stop = threading.Event()

    def sample():
        while not stop.wait(.02):
            rss.append(process.memory_info().rss)

    def step():
        with Image.open(photo) as img:
            tensor = preprocess(img, meta["size"])
        scores = probabilities(run_logits(session, tensor, meta), meta["temperature"])
        decide(scores[0], labels, meta["threshold"], meta["margin"])

    monitor = threading.Thread(target=sample, daemon=True)
    monitor.start()
    try:
        start = perf_counter()
        meta = json.loads(read_bounded(folder / "manifest.json", 65536))
        lab = read_bounded(folder / "labels.json", 524288)
        labels = validate_labels(json.loads(lab))
        validate_manifest(meta, labels, meta["domain"])
        model = read_bounded(folder / "model.onnx", MAX_MODEL)
        require(digest(model) == meta["model_sha256"] and digest(lab) == meta["labels_sha256"], "hash")
        session = cpu_session(model, meta, threads)
        step()
        cold = (perf_counter() - start) * 1000
        elapsed = []
        for _ in range(repeats):
            start = perf_counter()
            step()
            elapsed.append((perf_counter() - start) * 1000)
    finally:
        stop.set()
        monitor.join()
    rss.append(process.memory_info().rss)
    return {"cpu": platform.processor(), "os": platform.system(), "threads": threads,
            "onnxruntime": onnxruntime.__version__, "model_sha256": meta["model_sha256"],
            "model_bytes": len(model), "load_and_first_ms": cold, "runs": repeats,
            "warm_median_ms": float(np.median(elapsed)), "warm_p95_ms": float(np.percentile(elapsed, 95)),
            "sampled_peak_rss_mib": max(rss) / 2**20, "baseline_rss_mib": rss[0] / 2**20}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("photo", type=Path)
    cli.add_argument("--threads", type=int, choices=[1, 2], default=1)
    print(json.dumps(benchmark(**vars(cli.parse_args())), indent=2))
