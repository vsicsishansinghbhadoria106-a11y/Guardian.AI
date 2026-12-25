"""Matched field vs controlled tomato comparison. No optimizer or test IO."""
from collections import Counter, defaultdict
import json
from pathlib import Path

from .cohorts import LABELS
from .data import components, split_hash
from .india_policy import audit, verify_development


def matched_arms(plan):
    """Balance at the plant level with identical unsupported training examples."""
    summary = audit(plan)
    if summary["domain"] != "crop":
        raise ValueError("Expected a tomato plan")
    rows = [r for r in plan["rows"] if r["split"] != "locked"]
    sources = plan["sources"]
    units, farms = {}, defaultdict(set)
    train = []
    for row in rows:
        setting = sources[row["source"]]["setting"]
        role, label = row["split"], row["label"]
        if role != "train" and setting != "field":
            raise ValueError("Validation and calibration must be in the field")
        key = role, setting, label
        if units.setdefault(row["plant"], key) != key:
            raise ValueError("Ambiguous plant, condition or setting")
        farms[key].add(row["farm"])
        if role == "train":
            train.append(dict(row, group=row["plant"], dhash=int(row["dhash"], 16)))
    # No source gets extra weight from bursts or neighboring near-duplicates.
    buckets = defaultdict(list)
    for family in components(train):
        if len({units[row["plant"]] for row in family}) != 1:
            raise ValueError("Related plant views across experimental arms")
        row = min(family, key=lambda x: x["sha256"])
        _, setting, label = units[row["plant"]]
        buckets[setting, label].append(row)
    for items in buckets.values():
        items.sort(key=lambda r: split_hash(["india-tomato-01", r["sha256"]]))
    supported = LABELS[:-1]
    n = min(len(buckets[s, label]) for s in ("controlled", "field") for label in supported)
    n -= n % 2
    negatives = buckets["field", LABELS[-1]]
    if n < 2 or len(negatives) < n:
        raise ValueError("Insufficient matched plant groups or shared field negatives")
    arms = {}
    for name, fraction in (("controlled", 0), ("field", n), ("mixed", n//2)):
        selected = negatives[:n].copy()
        for label in supported:
            selected.extend(buckets["field", label][:fraction])
            selected.extend(buckets["controlled", label][:n-fraction])
        if any(len({r["farm"] for r in selected if r["label"] == label}) < 2 for label in LABELS):
            raise ValueError("Single farm dominates a training class")
        arms[name] = sorted(r["sha256"] for r in selected)
    for role in ("validation", "calibration"):
        if any(len(farms[role, "field", label]) < 2 for label in LABELS):
            raise ValueError("Insufficient farms per field class")
    return arms


def preflight(plan, root):
    summary = verify_development(plan, root)
    arms = matched_arms(plan)
    summary.update(arm_hashes={k: split_hash(v) for k,v in arms.items()},
                   arm_sizes={k: len(v) for k,v in arms.items()},
                   arms_per_file_histogram=dict(Counter(Counter(x for a in arms.values() for x in a).values())))
    return summary


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("development", type=Path)
    args = parser.parse_args()
    print(json.dumps(preflight(json.loads(args.plan.read_text(encoding="utf8")), args.development)))
