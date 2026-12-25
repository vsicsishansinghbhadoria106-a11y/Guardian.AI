"""Audit only aggregate outputs from the additional condition and India studies.

This module has no access to input photos, individual predictions or clinical IDs.
Do not run on HIBA, crop reserves or any new independent study.
"""
import json
from pathlib import Path
from math import isclose, isfinite
import numpy as np

from .condition_studies import ORAL_LABELS, PAD_LABELS
from .india_reptiles import LABELS as INDIA_LABELS
from .field_metrics import interval
from guardian_ml.metrics import summarize

LABELS = {"oral": ORAL_LABELS, "skin": PAD_LABELS, "reptile": INDIA_LABELS}
# Maxima before duplicate and dimension checks. SCC and MEL are pooled as unknown.
PAD = {"train": (154,146,58,47,35), "validation": (77,73,29,22,22),
       "calibration": (74,69,32,23,24), "test": (74,71,26,25,23)}


def matrix(rows, n):
    if (not isinstance(rows, list) or len(rows) != n or any(
            not isinstance(row, list) or len(row) != n or any(
                type(value) is not int or not 0 <= value <= 100_000 for value in row)
            for row in rows)):
        raise ValueError("Expected square nonnegative integer confusion counts")
    return np.array(rows, dtype=np.int64)


def analyze(domain, labels, raw, selective):
    """Rows are references. A rejection may only move a prediction to the last column."""
    if domain not in LABELS or labels != list(LABELS[domain]):
        raise ValueError("Unexpected study or label order")
    n = len(labels)
    a, b = matrix(raw,n), matrix(selective,n)
    counts = a.sum(axis=1)
    if (not counts.all() or not np.array_equal(counts,b.sum(axis=1))
            or (b[:,:-1] > a[:,:-1]).any()):
        raise ValueError("Missing class, changed supports or impossible decision transition")
    known, total = int(counts[:-1].sum()), int(counts.sum())
    correct = int(b[:-1,:-1].trace())
    before = int(a[:-1,:-1].trace())
    accepted = int(b[:,:-1].sum())
    missed = int(b[:-1,-1].sum())
    by_label = {}
    for i, label in enumerate(labels[:-1]):
        by_label[label] = dict(support=int(counts[i]), raw_correct=int(a[i,i]),
            correct_withheld=int(a[i,i]-b[i,i]), raw_other=int(a[i,-1]),
            wrong_accepted=int(b[i,:-1].sum()-b[i,i]),
            rejected=int(b[i,-1]), recall=interval(int(b[i,i]),int(counts[i])))
    stats = summarize(b, labels)["per_class"]
    return dict(accepted_accuracy=interval(correct,accepted), coverage=interval(accepted,total),
        supported_coverage=interval(known-missed,known), false_rejection=interval(missed,known),
        unsupported_acceptance=interval(int(b[-1,:-1].sum()),int(counts[-1])),
        unsupported_top_label_errors=int(a[-1,:-1].sum()),
        supported_macro_f1=float(np.mean([stats[k]["f1"] for k in labels[:-1]])),
        raw_correct=before, correct_withheld=before-correct,
        additional_rejections=int((b[:,-1]-a[:,-1]).sum()), by_label=by_label)


def check_pad(counts, exclusions):
    if (set(counts) != set(PAD) or set(exclusions) - {"invalid_dimensions", "similar_photos"}
            or any(type(v) is not int or v < 0 for v in exclusions.values())):
        raise ValueError("Unexpected skin cohort or exclusion type")
    dropped = 0
    for role, maxima in PAD.items():
        if set(counts[role]) != set(PAD_LABELS):
            raise ValueError("Missing skin support")
        for key, limit in zip(PAD_LABELS, maxima):
            actual = counts[role][key]
            if type(actual) is not int or not 0 < actual <= limit:
                raise ValueError("Skin count outside source fold")
            dropped += limit-actual
    if sum(exclusions.values()) != dropped:
        raise ValueError("Unexplained participant count change")


def review(domain, report):
    ev = report if domain == "reptile" else report["evaluation"]
    if "external" in ev or ev["independent_review"] != "pending" or ev["unknown_review"] != "pending":
        raise ValueError("Only original internal research reports are supported")
    t = ev["locked_test"]
    result = analyze(domain, t["labels"], t["raw"]["confusion"], t["after_rejection"]["confusion"])
    if domain == "skin":
        check_pad(report["counts"],report["exclusions"])
    if domain == "reptile":
        expected = [3]*6+[16]
    else:
        expected = [report["counts"]["test"][label] for label in t["labels"]]
    if [sum(row) for row in t["raw"]["confusion"]] != expected:
        raise ValueError("Mismatched test support")
    if (ev["parity_reference"] != "keras" or ev["parity_sample_count"] != len(t["labels"])
            or not isfinite(ev["parity_max_abs"]) or ev["parity_max_abs"] < 0):
        raise ValueError("Invalid FP32 parity record")
    for field, key in (("coverage","coverage"), ("known_coverage","supported_coverage"),
                       ("unknown_false_acceptance","unsupported_acceptance")):
        if not isclose(t[field], result[key]["rate"], abs_tol=1e-9):
            raise ValueError("Reported rate disagrees with matrix")
    if result["additional_rejections"] != t["uncertain_count"]:
        raise ValueError("Uncertainty count disagrees with matrix")
    return result


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("domain", choices=tuple(LABELS))
    parser.add_argument("aggregate", type=Path)
    args = parser.parse_args()
    if args.aggregate.stat().st_size > 1024*1024:
        raise ValueError("Provide a small aggregate JSON only")
    with args.aggregate.open(encoding="utf8") as handle:
        print(json.dumps(review(args.domain,json.load(handle)), indent=2, allow_nan=False))
