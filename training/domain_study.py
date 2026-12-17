"""Research only. Test an additional cosine-similarity gate without changing the original graph."""
from pathlib import Path
import argparse

import numpy as np

from guardian_ml.runtime import UNKNOWN, decide, digest, probabilities, validate_labels, validate_manifest
from .data import fingerprint, split_hash
from .export import tensor
from .fit import dump, Experiment, load
from .laptop import read, verify
from .plantdoc import probe
from .reviewed import reviewed_data


def normalize(x):
    if x.ndim != 2 or not np.isfinite(x).all():
        raise ValueError("Malformed feature matrix")
    lengths = np.linalg.norm(x, axis=1, keepdims=True)
    if np.any(lengths <= 1e-8):
        raise ValueError("Empty feature vector")
    return x / lengths


def centroids(x, y, count):
    # Only supported classes have a prototype. Include training reflections.
    if set(y) != set(range(count + 1)) or len(x) != len(y):
        raise ValueError("Bad training coverage")
    unit = normalize(x)
    return normalize(np.stack([unit[y == i].mean(axis=0) for i in range(count)]))


def threshold(similarities):
    """Fixed design. Keep at least 95% of supported calibration examples before score rejection."""
    if len(similarities) < 20 or not np.isfinite(similarities).all():
        raise ValueError("Insufficient calibration")
    return float(np.quantile(similarities, .05, method="lower"))


def assess(rows, cutoff):
    result = dict(known=0, known_accepted=0, correct=0, other=0, false_accepts=0, accepted=0, wrong=0)
    for truth, prediction, similarity in rows:
        known = truth != UNKNOWN
        result["known" if known else "other"] += 1
        if prediction is None or not np.isfinite(similarity) or similarity < cutoff:
            continue
        result["accepted"] += 1
        result["known_accepted" if known else "false_accepts"] += 1
        result["correct" if truth == prediction else "wrong"] += 1
    return result


def inspect(directory):
    import onnx
    import onnxruntime as ort

    verify(directory)
    fp = directory / "fp32"
    meta = read(fp / "manifest.json")
    labels = validate_labels(read(fp / "labels.json"))
    validate_manifest(meta, labels, "crop")
    cfg = Experiment(**read(directory / "experiment.json")["config"])
    sources = read(directory / "splits.json")
    train = [r for r in sources if r["split"] == "train"]
    arrays = []
    targets = []
    for i in range(0, len(train), 256):
        entry = load(directory / meta["architecture"] / f"train-{i}.npz")
        expected = [labels.index(row["label"]) for row in train[i:i+256]]
        np.testing.assert_array_equal(entry["y"], expected * (2 if cfg.flip else 1))
        arrays.append(entry["x"])
        targets.append(entry["y"])
    centers = centroids(np.concatenate(arrays), np.concatenate(targets), len(labels)-1)
    raw = (fp / "model.onnx").read_bytes()
    if digest(raw) != meta["model_sha256"]:
        raise ValueError("Changed graph")
    graph = onnx.load_model_from_string(raw)
    last = graph.graph.node[-1]
    if last.op_type != "Gemm" or last.output[0] != graph.graph.output[0].name:
        raise ValueError("Requires a final dense ONNX operator")
    graph.graph.output.append(onnx.helper.make_tensor_value_info(
        last.input[0], onnx.TensorProto.FLOAT, [1, centers.shape[1]]))
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = opts.inter_op_num_threads = 1
    opts.add_session_config_entry("session.intra_op.allow_spinning", "0")
    session = ort.InferenceSession(graph.SerializeToString(), sess_options=opts, providers=["CPUExecutionProvider"])
    port = session.get_inputs()[0].name
    root = Path("data/plantvillage")
    # Compare one cached vector per chunk to the exported encoder.
    for i, cached in enumerate(arrays):
        _, feature = session.run(None, {port: tensor(root, train[i*256], cfg)})
        np.testing.assert_allclose(feature[0], cached[0], rtol=.001, atol=.002)

    def score(folder, row):
        if fingerprint(folder / row["path"])[0] != row["pixels"]:
            raise ValueError("Changed example")
        logits, features = session.run(None, {port: tensor(folder, row, cfg)})
        probs = probabilities(logits, meta["temperature"])[0]
        decision = decide(probs, labels, meta["threshold"], meta["margin"])
        return row["label"], decision.label, float((normalize(features) @ centers.T).max())

    supported = [r for r in sources if r["split"] == "calibration" and r["label"] != UNKNOWN]
    cutoff = threshold([score(root, r)[2] for r in supported])
    report = dict(model_sha256=meta["model_sha256"], cutoff=cutoff, calibration_count=len(supported))
    print("Fitted from calibration only", report, flush=True)
    wildlife = Path("data/wildlife")
    _, unrelated, _ = reviewed_data(wildlife / "research.json")
    baseline = read(directory / "unrelated.json")
    if baseline["probe_sha256"] != split_hash(unrelated) or baseline["model_sha256"] != meta["model_sha256"]:
        raise ValueError("Rerun the matching unrelated image probe first")
    external = Path("data/plantdoc")
    evidence = read(fp / "evaluation.json")
    for name, folder, items in [
            ("locked_test", root, [r for r in sources if r["split"] == "test"]),
            ("external", external, probe(external, sources)),
            ("wildlife", wildlife, [dict(r, label=UNKNOWN) for r in unrelated])]:
        if name != "wildlife" and split_hash(items) != evidence[name]["evaluation_sha256"]:
            raise ValueError("Evaluation data changed")
        scored = [score(folder, row) for row in items]
        report[name] = dict(baseline=assess(scored, -2.), gated=assess(scored, cutoff))
        print(name, report[name], flush=True)
    dump(directory / "domain_study.json", report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Trusted full laptop crop experiment")
    inspect(parser.parse_args().directory)
