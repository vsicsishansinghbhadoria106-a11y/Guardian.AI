"""Export and evaluate only local research graphs. This format has no production loader."""
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
import json
import time

import numpy as np
from PIL import Image
from guardian_ml.metrics import calibrate
from guardian_ml.runtime import UNKNOWN, cpu_session, digest, image_contract, preprocess, run_logits
from .cohorts import LABELS, DOMAINS, read, split_hash, ROOT
from .export import write_float
from .field_fit import CONFIG, image
from .field_metrics import report
from .fit import dump, encoder, load

PARTITIONS = ("controlled", "development", "external", "unrelated")


def check_manifest(manifest):
    rows = [r for path in sorted(manifest.glob("*.json")) for r in read(path)]
    if split_hash(sorted(rows, key=lambda r: (r["source"], r["path"]))) != manifest.name:
        raise ValueError("Modified manifest")


def quality(x):
    gray = x[0].mean(axis=2)
    if not 35 <= gray.mean() <= 225 or gray.std() < 10:
        return "exposure"
    # Heuristic focus threshold. Count valid photos it withholds in every metric.
    lap = (4*gray[1:-1, 1:-1] - gray[1:-1, :-2] - gray[1:-1, 2:]
           - gray[:-2, 1:-1] - gray[2:, 1:-1])
    return "blur" if lap.var() < 12 else "ok"


def classify_sample(row, session, spec):
    file = Path(row["path"])
    if digest(file.read_bytes()) != row["sha256"]:
        raise ValueError("Evaluation file modified")
    entry = {key:row[key] for key in ("label", "domain", "category")}
    try:
        with Image.open(file) as photo:
            if min(photo.size) < 96:
                return dict(entry, quality="small")
            x = preprocess(photo, spec["size"])
    except (OSError, ValueError):
        return dict(entry, quality="corrupt")
    status = quality(x)
    if status != "ok":
        return dict(entry, quality=status)
    scores = run_logits(session, x, spec)[0]
    return dict(entry, quality="ok", logits=scores[:4], domain_logits=scores[4:])


def calibration(rows, session, spec):
    if not rows or any(r["split"] != "calibration" for r in rows):
        raise ValueError("Dedicated calibration examples required")
    records = [classify_sample(r, session, spec) for r in rows]
    ok = [r for r in records if r["quality"] == "ok"]
    return [calibrate([r[key] for r in ok], [labels.index(r[truth]) for r in ok])
            for key, truth, labels in [("logits", "label", LABELS), ("domain_logits", "domain", DOMAINS)]]


def evaluate(rows, session, spec):
    temps = [s["temperature"] for s in spec["calibration"]]
    timings = []
    results = []
    for row in rows:
        start = time.perf_counter()
        results.append(classify_sample(row, session, spec))
        timings.append((time.perf_counter()-start)*1000)
    summary = dict(split_sha256=split_hash(rows), size=len(rows),
                   median_ms=float(np.median(timings)), p95_ms=float(np.percentile(timings, 95)),
                   quality_counts=dict(Counter(r["quality"] for r in results)))
    summary["flat"] = report(results, temps, False)
    if spec["recipe"] != "control":
        summary["hierarchical"] = report(results, temps, True)
    return summary


def head_weights(folder, recipe):
    # Concatenate two small linear classifiers. One encoder pass yields both logit vectors.
    head = load(folder / recipe / "weights.npz")
    domain = load(folder / "domain/weights.npz")
    return {k:np.concatenate([head[k], domain[k]], axis=-1) for k in ("kernel", "bias")}


def finalize_graph(path):
    """Remove only unreferenced Keras normalization captures left by constant folding."""
    import onnx
    import re

    model = onnx.load(path, load_external_data=False)
    graph = model.graph
    ports = list(graph.input)
    if len(ports) > 1:
        # Reject nested graphs rather than overlooking captures of an outer input.
        if any(a.type in (onnx.AttributeProto.GRAPH, onnx.AttributeProto.GRAPHS)
               for node in graph.node for a in node.attribute):
            raise ValueError("Unexpected subgraph in CNN")
        used = {name for node in graph.node for name in node.input}
        used.update(port.name for port in graph.output)
        extras = [port for port in ports if port.name != "rgb"]
        if len(extras) != len(ports)-1 or "rgb" not in used:
            raise ValueError("Missing RGB image input")
        for port in extras:
            data = port.type.tensor_type
            if (port.name in used or data.elem_type != onnx.TensorProto.FLOAT
                    or [d.dim_value for d in data.shape.dim] != [1, 1, 1, 3]
                    or not re.search(r"/normalization(?:_\d+)*/(?:Sub/y|Sqrt/x):0$", port.name)):
                raise ValueError("Unexpected or connected auxiliary input")
        for port in extras:
            graph.input.remove(port)
    onnx.checker.check_model(model)
    if len(ports) > 1:
        temp = path.with_suffix(".checked")
        onnx.save(model, temp)
        temp.replace(path)


def export_candidate(manifest, folder, recipe, tuned=None):
    check_manifest(manifest)
    identity = read(folder / "configuration.json")
    if identity["manifest"] != manifest.name or recipe not in ("control", "mixed", "fine"):
        raise ValueError("Wrong run or recipe")
    version = digest(b"".join(Path(__file__).with_name(f).read_bytes() for f in
                     ("field_eval.py", "field_metrics.py", "export.py")))
    if tuned:
        version = digest(version.encode() + digest(tuned.read_bytes()).encode())
    artifact = folder / (recipe + "-" + version[:12])
    if (artifact / "manifest.json").exists():
        verify(artifact)
        return artifact
    artifact.mkdir(exist_ok=True)
    if recipe == "fine":
        import tensorflow as tf
        trained = tf.keras.models.load_model(tuned, compile=False)
        base = tf.keras.Model(trained.input, trained.get_layer("task").input)
        weights = [trained.get_layer(k).get_weights() for k in ("task", "gate")]
        params = dict(kernel=np.concatenate([w[0] for w in weights], axis=1),
                      bias=np.concatenate([w[1] for w in weights]))
    else:
        base = encoder(identity["backbone"], CONFIG)
        params = head_weights(folder, recipe)
    forward = write_float(base, params, SimpleNamespace(size=CONFIG.size, labels=LABELS+DOMAINS), artifact)
    finalize_graph(artifact / "model.onnx")
    graph = (artifact / "model.onnx").read_bytes()
    dump(artifact / "labels.json", dict(condition=list(LABELS), domain=list(DOMAINS)))
    spec = dict(schema="guardian-crop-research-1", version="0.2.0", status="candidate",
                intended_use="Offline experiments only", architecture=identity["backbone"], recipe=recipe,
                split_sha256=manifest.name, license=identity["config"]["license"], precision="fp32",
                size=CONFIG.size, input=image_contract(CONFIG.size), model_sha256=digest(graph),
                labels_sha256=digest((artifact / "labels.json").read_bytes()),
                output=dict(shape=[1, 7], dtype="float32", condition=[0,4], domain=[4,7]),
                quality=dict(min_side=96, mean=[35,225], contrast=10, laplacian=12),
                decision=dict(plant=.70, tomato_given_plant=.75, confidence=.75, margin=.15))
    session = cpu_session(graph, spec)
    calibration_set = read(manifest/"calibration.json")
    errors = []
    for label in LABELS:
        for r in [r for r in calibration_set if r["label"] == label][:3]:
            x = image(r, CONFIG.size)[None]
            a, b = forward(x).numpy(), run_logits(session, x, spec)
            np.testing.assert_allclose(a, b, atol=.002, rtol=.001)
            errors.append(float(np.max(np.abs(a-b))))
    spec["parity"] = dict(examples=len(errors), max_abs=max(errors))
    spec["calibration"] = calibration(calibration_set, session, spec)
    results = {}
    for key in PARTITIONS:
        rows = read(manifest / (key+".json"))
        if any(r["split"] != key for r in rows):
            raise ValueError("Changed split role")
        results[key] = evaluate(rows, session, spec)
        print(recipe, key, results[key]["flat"]["accepted_accuracy"], flush=True)
    dump(artifact / "evaluation.json", results)
    spec["report_sha256"] = digest((artifact / "evaluation.json").read_bytes())
    dump(artifact / "manifest.json", spec)
    verify(artifact)
    return artifact


def verify(artifact):
    spec = read(artifact / "manifest.json")
    for key, name in [("model","model.onnx"), ("labels","labels.json"), ("report","evaluation.json")]:
        if digest((artifact/name).read_bytes()) != spec[key+"_sha256"]:
            raise ValueError("Changed artifact")
    if (read(artifact/"labels.json") != dict(condition=list(LABELS), domain=list(DOMAINS))
            or spec["status"] != "candidate" or spec["input"] != image_contract(CONFIG.size)
            or spec["output"]["shape"] != [1,7]):
        raise ValueError("Unexpected research contract")
    return spec


def independent_once(manifest, artifact, reserved, record):
    """One explicit, preselected comparison. Keep this separate from all tuning loops."""
    check_manifest(manifest)
    spec = verify(artifact)
    if spec["split_sha256"] != manifest.name or record.exists() or spec["recipe"] == "control":
        raise ValueError("Wrong candidate or independent results already recorded")
    if not reserved or any(r["split"] != "locked" for r in reserved):
        raise ValueError("Wrong holdout")
    session = cpu_session((artifact/"model.onnx").read_bytes(), spec)
    result = evaluate(reserved, session, spec)
    with record.open("x", encoding="utf8") as f:
        json.dump(dict(model_sha256=spec["model_sha256"], evaluation=result), f, indent=2, allow_nan=False)
    return result


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    for method in ("control", "mixed"):
        print(export_candidate(args.manifest, args.folder, method))
