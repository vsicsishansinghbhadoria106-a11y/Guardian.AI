"""Selective performance on photo and source groups. No patient-level outputs."""
from collections import Counter
from math import sqrt
import numpy as np

from guardian_ml.metrics import summarize
from guardian_ml.runtime import UNKNOWN, decide, probabilities
from .cohorts import LABELS, DOMAINS


def interval(a, n):
    """Wilson 95% binomial interval. Approximate if groups share a farm or device."""
    out = dict(count=int(a), total=int(n), rate=None, ci95=None)
    if n:
        z = 1.95996398454
        p = a/n
        center = (p+z*z/(2*n))/(1+z*z/n)
        delta = z*sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
        out.update(rate=float(p), ci95=[max(0., float(center-delta)), min(1., float(center+delta))])
    return out


def calibration_quality(truth, values):
    if not truth:
        return None
    p = np.asarray(values, dtype=float)
    labels = np.array(truth, dtype=int)
    confidence = p.max(1)
    right = labels == p.argmax(1)
    buckets = np.minimum(9, (confidence*10).astype(int))
    ece = sum(abs(float((confidence[buckets == i]-right[buckets == i]).sum())) for i in range(10))/len(p)
    nll = -np.log(np.maximum(1e-12, p[np.arange(len(p)), labels])).mean()
    brier = np.sum((p - np.eye(p.shape[1])[labels])**2, axis=1).mean()
    return dict(ece10=ece, nll=float(nll), brier=float(brier), n=len(truth))


def route(condition, domain=None):
    if domain is not None:
        # One second small head on shared features. Its classes are mutually exclusive.
        plant = domain[0]+domain[1]
        if plant < .70:
            return None, "plant_gate"
        if domain[0] / plant < .75:
            return None, "crop_gate"
    final = decide(condition, LABELS, .75, .15)
    return final.label, final.status


def report(records, temperatures, hierarchical):
    """Records contain the true label, quality state, category and two pre-softmax heads."""
    matrix = np.zeros((len(LABELS), len(LABELS)), dtype=int)
    states = Counter()
    categories = {}
    y, unscaled, scaled, domain_truth, domain_probs = [], [], [], [], []
    for row in records:
        actual = LABELS.index(row["label"])
        predicted, reason = None, "quality"
        if row["quality"] == "ok":
            c = np.asarray(row["logits"])[None]
            d = np.asarray(row["domain_logits"])[None]
            p = probabilities(c, temperatures[0])[0]
            gate = probabilities(d, temperatures[1])[0]
            predicted, reason = route(p, gate if hierarchical else None)
            y.append(actual)
            unscaled.append(probabilities(c, 1.)[0])
            scaled.append(p)
            domain_truth.append(DOMAINS.index(row["domain"]))
            domain_probs.append(gate)
        states[reason] += 1
        matrix[actual, LABELS.index(predicted or UNKNOWN)] += 1
        group = categories.setdefault(row["category"], Counter())
        group["accepted"] += int(predicted is not None)
        group["total"] += 1
    known, unknown = int(matrix[:-1].sum()), int(matrix[-1].sum())
    accepted, correct = int(matrix[:, :-1].sum()), int(matrix[:-1, :-1].trace())
    bad = int(matrix[-1, :-1].sum())
    stats = summarize(matrix, LABELS)
    supported = [v["f1"] for k, v in stats["per_class"].items() if k != UNKNOWN and v["support"]]
    return dict(labels=list(LABELS), confusion=stats["confusion"], per_class=stats["per_class"],
                macro_f1=float(np.mean(supported)) if supported else None,
                macro_f1_including_other=stats["macro_f1"] if known and unknown and len(supported)==3 else None,
                coverage=interval(accepted, len(records)), valid_coverage=interval(accepted-bad, known),
                false_acceptance=interval(bad, unknown), false_rejection=interval(known-accepted+bad, known),
                accepted_accuracy=interval(correct, accepted), reasons=dict(states),
                raw_calibration=calibration_quality(y, unscaled), calibrated=calibration_quality(y, scaled),
                domain_calibration=calibration_quality(domain_truth, domain_probs) if hierarchical else None,
                acceptance_by_category={k:interval(v["accepted"], v["total"]) for k,v in categories.items()})
