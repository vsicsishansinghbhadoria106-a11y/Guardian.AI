"""Export locally produced Keras candidates to fixed-shape CPU graphs. Never register them."""
import json

import numpy as np
from PIL import Image

from guardian_ml.metrics import calibrate, evaluate
from guardian_ml.runtime import (cpu_session, digest, image_contract, preprocess, run_logits,
                                 validate_manifest)
from .data import split_hash, components
from .fit import dump, encoder, load

THRESHOLD, MARGIN = .75, .15  # experimental only, never sufficient for deployment


def write_float(base, params, cfg, folder):
    import tensorflow as tf
    import tf2onnx
    head = tf.keras.layers.Dense(len(cfg.labels), name="logits")
    model = tf.keras.Model(base.input, head(base.output))
    head.set_weights([params["kernel"], params["bias"]])
    model.save(folder / "reference.keras")

    spec = [tf.TensorSpec([1, cfg.size, cfg.size, 3], tf.float32, name="rgb")]

    @tf.function(input_signature=spec)
    def forward(x):
        return model(x, training=False)

    tf2onnx.convert.from_function(forward, input_signature=spec, opset=17,
                                 output_path=str(folder / "model.onnx"))
    return forward


def tensor(root, row, cfg):
    with Image.open(root / row["path"]) as photo:
        return preprocess(photo, cfg.size)


def quantize(fp32, target, root, training, cfg):
    import onnx
    from onnxruntime.quantization import CalibrationDataReader, QuantFormat, QuantType, quantize_static
    port = onnx.load(fp32).graph.input[0].name
    sample = [r for name in cfg.labels for r in sorted(
        (r for r in training if r["label"] == name and r["split"] == "train"),
        key=lambda r: r["pixels"])[:16]]

    class Representative(CalibrationDataReader):
        def __init__(self):
            self.cursor = iter(sample)

        def get_next(self):
            row = next(self.cursor, None)
            return None if row is None else {port: tensor(root, row, cfg)}

    quantize_static(str(fp32), str(target), Representative(), quant_format=QuantFormat.QDQ,
                    activation_type=QuantType.QInt8, weight_type=QuantType.QInt8,
                    per_channel=True, op_types_to_quantize=["Conv", "MatMul", "Gemm"])


def score(session, rows, root, cfg, meta):
    if not rows:
        raise ValueError("Missing evaluation examples")
    actual = [cfg.labels.index(r["label"]) for r in rows]
    logits = np.concatenate([run_logits(session, tensor(root, r, cfg), meta) for r in rows])
    return logits, actual


def export(root, rows, cfg, directory, winner, external=None, int8=True):
    """external is (directory, held-out rows). It must not influence any training decision."""
    if json.loads((directory / "comparison.json").read_text())["winner"] != winner:
        raise ValueError("Winner must be chosen by validation")
    if json.loads((directory / "experiment.json").read_text())["split_sha256"] != split_hash(rows):
        raise ValueError("Experiment split mismatch")
    if external is not None:
        if not external[1] or any(r["split"] != "external" for r in external[1]):
            raise ValueError("Expected independent examples")
        if any(len({r["split"] for r in group}) > 1 for group in components(rows + external[1])):
            raise ValueError("Overlapping external examples")
    params = load(directory / winner / "dense.npz")
    fp32 = directory / "fp32"
    fp32.mkdir(exist_ok=True)
    forward = write_float(encoder(winner, cfg), params, cfg, fp32)
    return assess_graphs(root, rows, cfg, directory, winner, external, int8, forward)


def assess_graphs(root, rows, cfg, directory, winner, external, int8, forward):
    """A second process may resume INT8 evaluation from an already checked FP32 graph."""
    calibration = [r for r in rows if r["split"] == "calibration"]
    test = [r for r in rows if r["split"] == "test"]
    fp32 = directory / "fp32"
    fp32.mkdir(exist_ok=True)
    checks = [tensor(root, next(r for r in calibration if r["label"] == key), cfg) for key in cfg.labels]
    if forward is None:
        reference = json.loads((fp32 / "manifest.json").read_text())
        model = (fp32 / "model.onnx").read_bytes()
        if (digest(model) != reference["model_sha256"] or split_hash(rows) != reference["split_sha256"]
                or winner != reference["architecture"] or list(cfg.labels) != json.loads((fp32 / "labels.json").read_text())):
            raise ValueError("Mismatched FP32 bundle")
        session = cpu_session(model, reference)
        expected = np.concatenate([run_logits(session, x, reference) for x in checks])
    else:
        expected = np.concatenate([forward(x).numpy() for x in checks])
    results = {}
    kinds = ["fp32"] if forward is not None else []
    if int8:
        kinds.append("int8")
    for kind in kinds:
        path = directory / kind
        path.mkdir(exist_ok=True)
        if kind == "int8":
            quantize(fp32 / "model.onnx", path / "model.onnx", root, rows, cfg)
        dump(path / "labels.json", list(cfg.labels))
        model = (path / "model.onnx").read_bytes()
        meta = dict(domain=cfg.domain, version="0.1.0", schema=1, status="candidate",
                    architecture=winner, precision=kind, dataset=cfg.dataset, license=cfg.license,
                    intended_use="Offline research only. No deployment.", size=cfg.size,
                    input=image_contract(cfg.size), output=dict(kind="logits", dtype="float32",
                    shape=[1, len(cfg.labels)]), threshold=THRESHOLD, margin=MARGIN,
                    model_sha256=digest(model), labels_sha256=digest((path / "labels.json").read_bytes()),
                    split_sha256=split_hash(rows))
        session = cpu_session(model, meta)
        observed = np.concatenate([run_logits(session, x, meta) for x in checks])
        error = float(np.max(np.abs(observed - expected)))
        if kind == "fp32":
            np.testing.assert_allclose(observed, expected, atol=2e-3, rtol=1e-3)
        fit = calibrate(*score(session, calibration, root, cfg, meta))
        meta["temperature"] = fit["temperature"]
        validate_manifest(meta, cfg.labels, cfg.domain)
        report = dict(model_sha256=meta["model_sha256"], split_sha256=meta["split_sha256"],
                      calibration=fit, parity_reference="keras" if forward is not None else "fp32",
                      parity_max_abs=error, parity_sample_count=len(checks),
                      model_bytes=len(model), independent_review="pending", unknown_review="pending")
        for name, source, subset in [("locked_test", root, test)] + (
                [("external", external[0], external[1])] if external else []):
            x, y = score(session, subset, source, cfg, meta)
            report[name] = evaluate(x, y, cfg.labels, meta["temperature"], THRESHOLD, MARGIN)
            report[name]["evaluation_sha256"] = split_hash(subset)
        dump(path / "evaluation.json", report)
        meta["evaluation_sha256"] = digest((path / "evaluation.json").read_bytes())
        dump(path / "manifest.json", meta)
        results[kind] = report
        print(kind, "test macro F1", report["locked_test"]["raw"]["macro_f1"], flush=True)
    return results
