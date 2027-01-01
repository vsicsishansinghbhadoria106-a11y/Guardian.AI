"""Aggregate validation diagnostics. No independent evaluation or clinical identifiers."""
from collections import Counter
import json
from pathlib import Path

import numpy as np

from guardian_ml.metrics import summarize
from guardian_ml.runtime import (UNKNOWN, MAX_MODEL, decide, digest, probabilities, read_bounded,
                                 validate_labels, validate_manifest)
from .field_metrics import calibration_quality, interval
from .india_policy import audit, CLINICAL


def crop_validation_input(path, size):
    """Prepare the parity input and separately record the offline retake reason."""
    from PIL import Image, ImageStat
    from guardian_ml.runtime import preprocess

    with Image.open(path) as image:
        small = min(image.size) < size
        batch = preprocess(image, size)
    if small:
        return batch, "resolution"
    stats = ImageStat.Stat(Image.fromarray(batch[0].astype("uint8")).convert("L"))
    if not 45 <= stats.mean[0] <= 220:
        return batch, "exposure"
    if stats.stddev[0] < 12:
        return batch, "contrast"
    return batch, None


def check_candidates(entries):
    """Check private candidate bundles against their audited plans before comparison."""
    hashes = set()
    checked = {}
    for plan, folder in entries:
        cohort = audit(plan)
        domain = cohort["domain"]
        root = Path(folder)
        meta = json.loads(read_bounded(root/"manifest.json", 65536))
        raw = read_bounded(root/"labels.json", 524288)
        labels = validate_labels(json.loads(raw))
        validate_manifest(meta, labels, domain)
        if (meta["status"] != "candidate" or meta["split_sha256"] != cohort["plan_sha256"]
                or meta["labels_sha256"] != digest(raw) or list(labels) != plan["labels"]):
            raise ValueError("Wrong candidate, split or label order")
        sha = digest(read_bounded(root/"model.onnx", MAX_MODEL))
        if sha != meta["model_sha256"] or sha in hashes or domain in checked:
            raise ValueError("Repeated or changed model")
        hashes.add(sha)
        checked[domain] = meta
    return checked


def _summary(matrix, labels):
    stats = summarize(matrix, labels)
    supported = [stats["per_class"][k] for k in labels[:-1]]
    stats["supported_macro_f1"] = (sum(v["f1"] for v in supported)/len(supported)
                                   if all(v["support"] for v in supported) else None)
    known, unknown = int(matrix[:-1].sum()), int(matrix[-1].sum())
    rejected, accepted = int(matrix[:-1, -1].sum()), int(matrix[:, :-1].sum())
    correct = int(matrix[:-1, :-1].trace())
    stats.update(supported_coverage=interval(known-rejected, known),
                 false_rejection=interval(rejected, known),
                 false_acceptance=interval(int(matrix[-1, :-1].sum()), unknown),
                 accepted_accuracy=interval(correct, accepted))
    for i, label in enumerate(labels[:-1]):
        stats["per_class"][label].update(
            recall_interval=interval(int(matrix[i, i]), int(matrix[i].sum())),
            precision_interval=interval(int(matrix[i, i]), int(matrix[:, i].sum())))
    return stats


def _metrics(rows, outputs, labels, temperature, threshold, margin):
    n = len(labels)
    raw = np.zeros((n, n), dtype=int)
    final = np.zeros_like(raw)
    truth, unscaled, calibrated = [], [], []
    reasons = Counter()
    dangerous = 0
    for row in rows:
        i = labels.index(row["label"])
        logits = outputs[row["sha256"]]
        if logits is None:  # QC failure still counts against end-to-end coverage.
            reasons["quality"] += 1
            final[i, -1] += 1
            continue
        logits = np.asarray(logits)
        if logits.shape != (n,) or logits.dtype.kind not in "fiu":
            raise ValueError("Unexpected model output dimensions or type")
        p = probabilities(logits[None], temperature)[0]
        truth.append(i)
        unscaled.append(probabilities(logits[None], 1.)[0])
        calibrated.append(p)
        raw[i, p.argmax()] += 1
        decision = decide(p, labels, threshold, margin)
        reasons[decision.status] += 1
        j = labels.index(decision.label or UNKNOWN)
        final[i, j] += 1
        dangerous += int(j != n-1 and i != j and p[j] >= .90)
    return dict(n=len(rows), scored=len(truth), decisions=dict(reasons),
                raw=_summary(raw, labels) if truth else None,
                final=_summary(final, labels), confident_errors=interval(dangerous, len(rows)),
                before=calibration_quality(truth, unscaled), after=calibration_quality(truth, calibrated))


def validation_report(plan, outputs, *, temperature, threshold=.75, margin=.15):
    """Exact, complete validation key set. None is a recorded quality failure only."""
    summary = audit(plan)
    rows = [r for r in plan["rows"] if r["split"] == "validation"]
    if not isinstance(outputs, dict) or set(outputs) != {r["sha256"] for r in rows}:
        raise ValueError("Expected all and only validation outputs")
    if any(type(v) not in (float, int) or not low <= v <= high for v, low, high in
           ((temperature, .05, 20), (threshold, .01, 1), (margin, .001, 1))):
        raise ValueError("Invalid operating point")
    args = outputs, plan["labels"], temperature, threshold, margin
    result = _metrics(rows, *args)
    by_state = {}
    for state in sorted({r["state"] for r in rows}):
        subset = [r for r in rows if r["state"] == state]
        units = len({r[summary["group_unit"]] for r in subset})
        if plan["domain"] in CLINICAL and units < 10:
            continue
        by_state[state] = dict(groups=units, **_metrics(subset, *args))
    return dict(result, domain=plan["domain"], labels=plan["labels"], stage="validation",
                plan_sha256=summary["plan_sha256"], groups=summary["groups"]["validation"],
                temperature=temperature, threshold=threshold, margin=margin, by_state=by_state)
