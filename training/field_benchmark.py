"""Time a local dual-head research export. Report process memory, never predictions."""
import argparse
import json
from pathlib import Path
import threading
from time import perf_counter

import numpy as np

from guardian_ml.runtime import cpu_session, digest, probabilities
from .cohorts import read
from .field_eval import check_manifest, classify_sample, verify
from .field_metrics import route


def benchmark(manifest, bundle, threads=1, repeats=30):
    import onnxruntime
    import psutil
    if threads not in (1, 2) or not 5 <= repeats <= 500:
        raise ValueError("Use one or two CPU threads and 5–500 repeats")
    check_manifest(manifest)
    rows = read(manifest/"external.json")
    if not rows or any(r["split"] != "external" for r in rows):
        raise ValueError("External development inputs required")
    proc = psutil.Process()
    memory = [proc.memory_info().rss]
    stop = threading.Event()

    def sample():
        while not stop.wait(.02):
            memory.append(proc.memory_info().rss)

    def step(row):
        photo = classify_sample(row, session, spec)
        if photo["quality"] != "ok":
            raise ValueError("Retake shortcut in latency benchmark")
        condition, domain = (probabilities(np.asarray([photo[key]]), calibration["temperature"])[0]
                             for key, calibration in zip(("logits", "domain_logits"), spec["calibration"]))
        route(condition, domain)

    timer = threading.Thread(target=sample, daemon=True)
    timer.start()
    try:
        start = perf_counter()
        spec = verify(bundle)
        graph = (bundle/"model.onnx").read_bytes()
        if (spec["split_sha256"] != manifest.name or digest(graph) != spec["model_sha256"]
                or spec["recipe"] not in ("mixed", "fine")):
            raise ValueError("Unexpected experiment")
        session = cpu_session(graph, spec, threads)
        step(rows[0])
        cold = 1000*(perf_counter()-start)
        times = []
        for i in range(repeats):
            row = rows[i*len(rows)//repeats]
            start = perf_counter()
            step(row)
            times.append(1000*(perf_counter()-start))
    finally:
        stop.set()
        timer.join()
    memory.append(proc.memory_info().rss)
    return dict(recipe=spec["recipe"], model_sha256=spec["model_sha256"], bytes=len(graph),
                threads=threads, repeats=repeats, onnxruntime=onnxruntime.__version__,
                load_and_first_ms=cold, median_ms=float(np.median(times)),
                p95_ms=float(np.percentile(times,95)), peak_process_mib=max(memory)/2**20)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--threads", type=int, choices=(1,2), default=1)
    print(json.dumps(benchmark(**vars(parser.parse_args())), allow_nan=False))
