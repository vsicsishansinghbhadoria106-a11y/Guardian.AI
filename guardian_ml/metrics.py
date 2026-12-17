"""Calibration uses validation logits only. Unknown is the last output, never a displayed class."""
import numpy as np
from .runtime import probabilities, decide, require, validate_labels


def dataset(logits, targets):
    x, y = np.asarray(logits), np.asarray(targets)
    require(x.ndim == 2 and len(x) > 0 and x.shape[1] >= 3 and np.isfinite(x).all(), "expected logits")
    require(y.shape == (len(x),) and y.dtype.kind in "iu" and y.min() >= 0 and y.max() < x.shape[1],
            "expected class indices")
    return x, y


def calibrate(logits, targets):
    """One scalar chosen by validation negative log likelihood. No test-data fitting."""
    x, y = dataset(logits, targets)
    require(len(set(y)) == x.shape[1], "missing calibration class")
    def nll(temp):
        p = probabilities(x, float(temp))[np.arange(len(y)), y]
        return float(-np.log(np.maximum(p, 1e-30)).mean())
    temp = float(min(np.geomspace(.1, 10, 101), key=nll))
    return {"temperature": temp, "nll_before": nll(1.), "nll_after": nll(temp)}


def ratio(num, den):
    return float(num / den) if den else None


def summarize(matrix, names):
    result = {}
    for i, name in enumerate(names):
        actual, predicted = matrix[i].sum(), matrix[:, i].sum()
        tp = matrix[i, i]
        result[name] = {"support": int(actual), "precision": ratio(tp, predicted),
                        "recall": ratio(tp, actual), "f1": ratio(2 * tp, actual + predicted)}
    return {"confusion": matrix.tolist(), "per_class": result,
            "accuracy": ratio(np.trace(matrix), matrix.sum()),
            "macro_f1": float(np.mean([r["f1"] or 0 for r in result.values()]))}


def evaluate(logits, targets, labels, temperature, threshold, margin):
    names = validate_labels(list(labels))
    x, y = dataset(logits, targets)
    n = len(names)
    require(x.shape[1] == n, "mismatched class count")
    p = probabilities(x, temperature)
    raw = np.zeros((n, n), dtype=int)
    np.add.at(raw, (y, p.argmax(1)), 1)
    # Last column is abstention (explicit unknown OR uncertainty).
    decisions = [decide(row, names, threshold, margin) for row in p]
    pred = np.array([names.index(d.label) if d.label else n - 1 for d in decisions])
    selective = np.zeros_like(raw)
    np.add.at(selective, (y, pred), 1)
    accepted = pred < n - 1
    known = y < n - 1
    return {"labels": list(names), "raw": summarize(raw, names),
            "after_rejection": summarize(selective, names),
            "coverage": float(accepted.mean()),
            "known_coverage": ratio((known & accepted).sum(), known.sum()),
            "accepted_error": ratio(((pred != y) & accepted).sum(), accepted.sum()),
            "unknown_false_acceptance": ratio((~known & accepted).sum(), (~known).sum()),
            "uncertain_count": sum(d.status == "uncertain" for d in decisions)}
