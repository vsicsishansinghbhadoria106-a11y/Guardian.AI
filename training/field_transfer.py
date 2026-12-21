"""Budget-matched field transfer study. Uses development images only, never OLID I."""
from collections import Counter
from dataclasses import replace
from pathlib import Path

import numpy as np
from PIL import Image

from guardian_ml.metrics import calibrate, evaluate
from guardian_ml.runtime import digest, probabilities
from .cohorts import LABELS, read, split_hash
from .field_eval import quality
from .field_fit import CONFIG, image
from .field_metrics import calibration_quality, interval
from .field_protocol import validate
from .fit import checkpoint, dump, encoder, fit_head, load


def plan(train, seed=2026):
    """Resplit the previous training pool only. One row per prior duplicate component."""
    if (any(r["split"] != "train" or r["source"] not in ("pv", "slif") or
            r["label"] not in LABELS or not r["group"] for r in train)
            or any(len({r[k] for r in train}) != len(train) for k in ("group", "sha256", "path"))):
        raise ValueError("Need unique development training groups")
    def order(r):
        return digest(f'{seed}/{r["group"]}'.encode())
    out = {key: [] for key in ("controlled_only", "field_only", "mixed", "validation", "calibration")}
    for label in LABELS:
        def take(source):
            return sorted((r for r in train if r["source"] == source and r["label"] == label), key=order)
        field, pv = take("slif"), take("pv")
        held = max(1, round(len(field) * .2))
        field_train = field[2*held:]
        n = len(field_train)
        if n < 4 or len(pv) < n:
            raise ValueError("Insufficient comparable sources")
        out["validation"].extend(dict(r, split="validation") for r in field[:held])
        out["calibration"].extend(dict(r, split="calibration") for r in field[held:2*held])
        out["controlled_only"].extend(pv[:n])
        out["field_only"].extend(field_train)
        out["mixed"].extend(field_train[:n//2] + pv[n//2:n])
    return out


def selective(logits, rows, temperature, status):
    """Count low-quality examples as rejected, and never include them in ECE."""
    labels = np.array([LABELS.index(r["label"]) for r in rows])
    valid = np.array([q == "ok" for q in status])
    if len(labels) != len(status) or not valid.any():
        raise ValueError("No measurable predictions")
    y, x = labels[valid], logits[valid]
    result = evaluate(x, y, LABELS, temperature, .75, .15)
    matrix = np.asarray(result["after_rejection"]["confusion"])
    for k in labels[~valid]:
        matrix[k, -1] += 1
    from guardian_ml.metrics import summarize
    summary = summarize(matrix, LABELS)
    supported = [summary["per_class"][l] for l in LABELS[:-1] if summary["per_class"][l]["support"]]
    accepted = int(matrix[:, :-1].sum())
    known = int(matrix[:-1].sum())
    correct = int(matrix[:-1, :-1].trace())
    return dict(macro_f1=float(np.mean([v["f1"] for v in supported])) if supported else None,
                per_class=summary["per_class"], confusion=summary["confusion"],
                raw=calibration_quality(y.tolist(), probabilities(x, 1.)),
                calibrated=calibration_quality(y.tolist(), probabilities(x, temperature)),
                accepted_accuracy=interval(correct, accepted), coverage=interval(accepted, len(rows)),
                false_rejection=interval(int(matrix[:-1, -1].sum()), known),
                false_acceptance=interval(int(matrix[-1, :-1].sum()), int(matrix[-1].sum())),
                quality=dict(Counter(status)))


def selection(metrics):
    """Choose a comparison reference using only field validation. No automatic release."""
    if set(metrics) != {"controlled_only", "field_only", "mixed"}:
        raise ValueError("Incomplete comparison")
    def score(m):
        values = [m["accepted_accuracy"]["rate"], 1-m["false_rejection"]["rate"],
                  1-m["false_acceptance"]["rate"], m["macro_f1"],
                  min(m["per_class"][k]["recall"] for k in LABELS[:-1])]
        # A zero-recall class or blanket rejection prevents a nomination.
        return len(values)/sum(1/v for v in values) if all(values) else 0.
    scores = {k:score(v) for k, v in metrics.items()}
    return dict(scores=scores, reference=max(scores, key=scores.get) if max(scores.values()) else None)


def mask_border(x):
    """Occlude a fixed outer band. Plant tissue can also be affected."""
    result = x.copy()
    n = len(x)//8
    result[:n] = result[-n:] = result[:, :n] = result[:, -n:] = 127.
    return result


def run(manifest, out):
    import tensorflow as tf
    import PIL
    validate(manifest)
    samples = read(manifest/"train.json")
    cohorts = plan([r for r in samples if r["source"] in ("pv", "slif")])
    signature = dict(cohort=manifest.name, python_modules=[digest(Path(__file__).with_name(n).read_bytes())
                     for n in ("field_transfer.py", "field_fit.py", "fit.py", "field_metrics.py")],
                     versions=[tf.__version__, tf.keras.__version__, PIL.__version__, np.__version__])
    folder = out/split_hash(signature)[:20]
    folder.mkdir(exist_ok=True, parents=True)
    target = folder/"comparison.json"
    if target.exists():
        return target
    dump(folder/"protocol.json", dict(signature=signature, groups={k:[r["group"] for r in v]
                                                                  for k,v in cohorts.items()}))
    cfg = replace(CONFIG, dataset="Matched PV and SLIF field development")
    tf.config.experimental.enable_tensor_float_32_execution(False)
    base = encoder("MobileNetV3Small", cfg)
    forward = tf.function(lambda x: base(x, training=False), autograph=False, reduce_retracing=True)
    cache = {}

    def extract(rows, view="raw"):
        if any(r["split"] not in ("train","validation","calibration","external","controlled",
                                  "unrelated","development") for r in rows):
            raise ValueError("Forbidden role")
        if view == "augmented" and any(r["split"] != "train" for r in rows):
            raise ValueError("Augmentation outside training")
        key = split_hash([view, rows])
        if key not in cache:
            path = folder/(key+".npz")
            if not path.exists():
                statuses, vectors = [], []
                for pos in range(0, len(rows), cfg.batch):
                    batch = []
                    for r in rows[pos:pos+cfg.batch]:
                        try:
                            x = image(r, cfg.size, 0 if view == "augmented" else None)
                            with Image.open(r["path"]) as im:
                                check = "small" if min(im.size) < 96 else quality(x[None])
                        except OSError:
                            if r["source"] != "retake" or digest(Path(r["path"]).read_bytes()) != r["sha256"]:
                                raise
                            x, check = np.zeros((cfg.size, cfg.size, 3), dtype="float32"), "corrupt"
                        statuses.append(check)
                        batch.append(mask_border(x) if view == "border" else x)
                    vectors.append(forward(np.stack(batch)).numpy())
                checkpoint(path, key=key, x=np.concatenate(vectors), status=np.array(statuses))
            saved = load(path)
            if (saved["key"].item() != key or len(saved["status"]) != len(rows)
                    or len(saved["x"]) != len(rows) or not np.isfinite(saved["x"]).all()):
                raise ValueError("Changed feature block")
            cache[key] = (saved["x"], saved["status"].tolist())
        return cache[key]

    def targets(items):
        return np.array([LABELS.index(r["label"]) for r in items])
    validation, cal = cohorts["validation"], cohorts["calibration"]
    vx, vq = extract(validation)
    heads, choices = {}, {}
    training = sorted({r["path"]:r for k in ("controlled_only","field_only") for r in cohorts[k]}.values(),
                      key=lambda r:r["path"])
    idx = {r["path"]:i for i,r in enumerate(training)}
    raw = extract(training)[0]
    aug = extract(training, "augmented")[0]
    for recipe in ("controlled_only","field_only","mixed","mixed_plain"):
        rows = cohorts["mixed" if recipe == "mixed_plain" else recipe]
        dest = folder/recipe
        dest.mkdir(exist_ok=True)
        indices = [idx[r["path"]] for r in rows]
        # Keep the same number of optimizer steps for the no-augmentation comparison.
        second = raw if recipe == "mixed_plain" else aug
        x = np.concatenate([raw[indices], second[indices]])
        kernel, bias, state = fit_head((x, targets(rows*2)), (vx, targets(validation)), cfg, dest)
        heads[recipe] = (kernel, bias)
        choices[recipe] = selective(vx@kernel+bias, validation, 1., vq)
    decision = selection({k:v for k,v in choices.items() if k != "mixed_plain"})
    dump(folder/"validation-choice.json", decision)
    print("Pre-calibration field choice", decision, flush=True)
    cx, cq = extract(cal)
    valid = np.array([v == "ok" for v in cq])
    reports = {}
    for key,(kernel,bias) in heads.items():
        calibration = calibrate(cx[valid]@kernel+bias, targets(cal)[valid])
        reports[key] = dict(calibration=calibration, validation=choices[key])
    # Development probes are read only after fitting, selection and calibration.
    for split in ("external", "controlled", "development", "unrelated"):
        rows = read(manifest/(split+".json"))
        if any(r["split"] != split for r in rows):
            raise ValueError("Unexpected development split")
        features, status = extract(rows)
        for key,(kernel,bias) in heads.items():
            temp = reports[key]["calibration"]["temperature"]
            logits = features@kernel+bias
            info = selective(logits, rows, temp, status)
            if split == "external":
                info["unscaled"] = selective(logits, rows, 1., status)
                border = extract(rows, "border")[0]@kernel+bias
                info["border_changes"] = int((logits.argmax(1) != border.argmax(1)).sum())
                info["border_masked"] = selective(border, rows, temp, status)
            reports[key][split] = info
        print("Finished", split, flush=True)
    dump(target, dict(counts={k:dict(Counter(r["label"] for r in v)) for k,v in cohorts.items()},
                      selection=decision, reports=reports))
    return target


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    print(run(parser.parse_args().manifest, Path(".local/transfer")))
