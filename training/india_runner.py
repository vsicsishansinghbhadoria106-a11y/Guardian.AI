"""Development-only offline training. No protected-test reader or release path."""
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import ZipFile, ZIP_DEFLATED

from .india_jobs import JOBS, download, readiness, unpack


def package(domain, result, bundle, target, allow_model=False):
    """An allowlist prevents photo, checkpoint and clinical model transfer."""
    from .india_policy import CLINICAL
    if domain in CLINICAL and allow_model:
        raise ValueError("Clinical export must be aggregate only")
    allowed = ["labels.json", "manifest.json", "model.onnx"] if allow_model else []
    with ZipFile(target, "x", compression=ZIP_DEFLATED, allowZip64=True) as z:
        z.writestr("aggregate.json", json.dumps(result, allow_nan=False, indent=2))
        for name in allowed:
            z.write(bundle/name, name)
    with ZipFile(target) as z:
        if z.testzip() is not None or set(z.namelist()) != {"aggregate.json", *allowed}:
            raise ValueError("Result package verification failed")


def export_fp32(base, params, cfg, bundle):
    """Check fresh graphs before hashing, parity tests or packaging."""
    from .export import write_float
    from .field_eval import finalize_graph

    forward = write_float(base, params, cfg, bundle)
    finalize_graph(bundle/"model.onnx")
    return forward


def train_one(plan, root, cfg, selected, arm, architecture, folder):
    import numpy as np
    from guardian_ml.metrics import calibrate
    from guardian_ml.runtime import cpu_session, image_contract, run_logits, probabilities, decide
    from .data import split_hash
    from .export import tensor
    from .fit import encoder, features, fit_head, dump
    from .india_policy import audit
    from .india_evaluation import (check_candidates, crop_calibration_rows, crop_temperature,
                                   crop_validation_input, validation_report)

    summary = audit(plan)
    if summary["domain"] != cfg.domain or tuple(plan["labels"]) != tuple(cfg.labels):
        raise ValueError("Wrong training domain or label order")
    splits = {key: [dict(r, path=r["sha256"]) for r in plan["rows"] if r["split"] == key
                    and (key != "train" or r["sha256"] in selected)]
              for key in ("train", "validation", "calibration")}
    if set(selected) != {r["path"] for r in splits["train"]}:
        raise ValueError("Unexpected training member")
    if cfg.domain == "crop":
        screened_calibration = crop_calibration_rows(plan, root, cfg.size)
        splits["calibration"] = screened_calibration[0]
    folder.mkdir(exist_ok=True, parents=True)
    base = encoder(architecture, cfg)
    data = {k: features(base, root, rows, cfg, folder, k) for k, rows in splits.items()}
    kernel, bias, state = fit_head(data["train"], data["validation"], cfg, folder)
    x, y = data["calibration"][:2]
    if cfg.domain == "crop":
        calibration = crop_temperature(screened_calibration, x @ kernel + bias, y, cfg.labels)
    else:
        calibration = calibrate(x @ kernel + bias, y)
    temp = calibration["temperature"]
    with TemporaryDirectory(dir=folder) as tmp:
        bundle = Path(tmp)
        forward = export_fp32(base, dict(kernel=kernel, bias=bias), cfg, bundle)
        dump(bundle/"labels.json", list(cfg.labels))
        model = (bundle/"model.onnx").read_bytes()
        meta = dict(schema=1, status="candidate", version="0.1.0", domain=cfg.domain, size=cfg.size,
                    input=image_contract(cfg.size), output=dict(shape=[1,len(cfg.labels)],
                    dtype="float32", kind="logits"), intended_use="India research validation only",
                    model_sha256=sha256(model).hexdigest(), architecture=architecture,
                    labels_sha256=sha256((bundle/"labels.json").read_bytes()).hexdigest(),
                    split_sha256=summary["plan_sha256"], training_sha256=split_hash(sorted(selected)),
                    threshold=.75, margin=.15, temperature=temp, dataset=cfg.dataset, license=cfg.license)
        dump(bundle/"manifest.json", meta)
        check_candidates([(plan, bundle)])
        ort = cpu_session(model, meta)
        logits, error = {}, 0.
        retakes = {}
        for row in splits["validation"]:
            if cfg.domain == "crop":
                batch, reason = crop_validation_input(root/row["path"], cfg.size)
                if reason:
                    retakes[row["path"]] = reason
            else:
                batch = tensor(root, row, cfg)
            native = np.asarray(forward(batch))
            offline = run_logits(ort, batch, meta)
            if native.shape != offline.shape or not np.isfinite(native).all():
                raise ValueError("Non-finite or mismatched logits")
            error = max(error, float(np.max(np.abs(native-offline))))
            decisions = [decide(probabilities(a, temp)[0], cfg.labels, .75, .15) for a in (native, offline)]
            if error > .001 or decisions[0] != decisions[1]:
                raise ValueError("FP32 parity check failed")
            logits[row["path"]] = offline[0]
        report = validation_report(plan, logits, temperature=temp)
        result = dict(config=asdict(cfg), stage="development", architecture=architecture,
                      arm=arm, history=state["history"].tolist(), best_epoch=state["best_epoch"],
                      calibration=calibration, validation=report, parity_max_abs=error,
                      parity_count=len(logits), model_bytes=len(model), independent_test="locked")
        if cfg.domain == "crop":
            # Preserve every parity comparison and unscreened prediction in the
            # original aggregate. Count every retake in end-to-end denominators.
            screened = {k: None if k in retakes else v for k, v in logits.items()}
            result["offline_validation"] = validation_report(plan, screened, temperature=temp)
            result["retake_reasons"] = dict(Counter(retakes.values()))
            # A fixed diagnostic only. It cannot alter the candidate, threshold or primary report.
            alternate = calibration["one_per_plant"]["temperature"]
            shadow = (result["offline_validation"] if alternate == temp else
                      validation_report(plan, screened, temperature=alternate))
            result["plant_sensitivity"] = dict(temperature=alternate, final=shadow["final"],
                confident_errors=shadow["confident_errors"], after=shadow["after"])
        return result, {name:(bundle/name).read_bytes() for name in ("model.onnx","manifest.json","labels.json")}


def run(domain, work, output, *, cloud=False):
    status = readiness(domain, cloud)
    if not status["ready"]:
        return status
    import numpy as np
    import tensorflow as tf
    from .data import split_hash
    from .fit import Experiment
    from .india_crop import matched_arms
    from .india_policy import CLINICAL, audit
    job = JOBS[domain]
    devices = tf.config.list_physical_devices("GPU")
    for device in devices:
        tf.config.experimental.set_memory_growth(device, True)
    print("TensorFlow", tf.__version__, "GPU count", len(devices), flush=True)
    clinical = domain in CLINICAL
    work.mkdir(exist_ok=True, parents=True)
    output.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=work) as tmp:
        temp = Path(tmp)
        root = temp/"originals"
        root.mkdir()
        plan = unpack(download(job, temp), domain, root)
        summary = audit(plan)
        arms = matched_arms(plan) if domain == "crop" else {
            "grouped":sorted(r["sha256"] for r in plan["rows"] if r["split"] == "train")}
        cfg = Experiment(domain, "India "+summary["plan_sha256"], job["license"],
                         tuple(plan["labels"]), flip=domain == "crop")
        code = {p.name:sha256(p.read_bytes()).hexdigest() for p in Path(__file__).parent.glob("*.py")}
        run_key = split_hash([asdict(cfg), code, tf.__version__, np.__version__, job["sha256"]])
        checkpoints = (temp if clinical else work)/"checkpoints"/run_key
        run_dir = output/(domain+"-"+uuid4().hex)
        run_dir.mkdir()
        reports = []
        allow_model = not clinical and job.get("model_export_permitted") is True
        for arm, selection in arms.items():
            for architecture in ("MobileNetV3Small", "EfficientNetB0"):
                key = arm+"-"+architecture
                report, assets = train_one(plan, root, cfg, selection, arm, architecture,
                                           checkpoints/key)
                report["experiment"] = run_key
                report["training_count"] = len(selection)
                report["attribution"] = job["attribution"]
                folder = temp/key
                folder.mkdir()
                if allow_model:
                    for name, value in assets.items():
                        (folder/name).write_bytes(value)
                package(domain, report, folder, run_dir/(key+".zip"), allow_model)
                reports.append(report)
                del assets
        index = dict(domain=domain, ready=True, run=str(run_dir), reports=reports)
        return index


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("domain", choices=("crop","skin","oral","reptile"))
    parser.add_argument("--colab", action="store_true")
    parser.add_argument("--root", type=Path, default=Path(".local/india-jobs"))
    args = parser.parse_args()
    summary = run(args.domain, args.root/"work", args.root/"results", cloud=args.colab)
    if summary["ready"]:
        (args.root/"latest.json").write_text(json.dumps(summary, allow_nan=False), encoding="utf8")
        print("New development outputs", summary["run"])
    else:
        print(summary["reason"])
