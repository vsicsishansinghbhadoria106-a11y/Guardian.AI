"""Matched field vs controlled tomato comparison. No optimizer or test IO."""
from collections import Counter, defaultdict
import json
from pathlib import Path

from .cohorts import LABELS
from .data import components, split_hash
from .india_policy import audit, verify_development


def _interleave(items):
    """One plant per farm per round until the smaller farms are exhausted."""
    ranks = {}
    ordered = []
    for row in sorted(items, key=lambda r: split_hash(["india-tomato-01", r["sha256"]])):
        farm = row["farm"]
        rank = ranks.get(farm, 0)
        ranks[farm] = rank + 1
        ordered.append((rank, row))
    # Stable order preserves deterministic hash ties within each round.
    return [row for _, row in sorted(ordered, key=lambda x: x[0])]


def _check_lineage(rows):
    """Even within one role, contradictory groups cannot count as independent."""
    links = {}
    for row in rows:
        for child, parent in (("farm", "state"), ("plant", "farm"), ("session", "farm"),
                              ("parent", "plant"), ("parent", "session")):
            key = child, row[child], parent
            if links.setdefault(key, row[parent]) != row[parent]:
                raise ValueError(f"Inconsistent {child} to {parent} grouping")


def matched_arms(plan):
    """Balance at the plant level with identical unsupported training examples."""
    summary = audit(plan)
    if summary["domain"] != "crop":
        raise ValueError("Expected a tomato plan")
    rows = [r for r in plan["rows"] if r["split"] != "locked"]
    _check_lineage(rows)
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
    for bucket, items in buckets.items():
        buckets[bucket] = _interleave(items)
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
            field = buckets["field", label][:fraction]
            paper = buckets["controlled", label][:n-fraction]
            # With two units, the first field and controlled plants can share a
            # farm even when both full arms have two farms. Use the other site.
            if n == 2 and fraction == 1 and field[0]["farm"] == paper[0]["farm"]:
                paper = buckets["controlled", label][1:2]
            selected.extend(field)
            selected.extend(paper)
        if any(len({r["farm"] for r in selected if r["label"] == label}) < 2 for label in LABELS):
            raise ValueError("Single farm dominates a training class")
        arms[name] = sorted(r["sha256"] for r in selected)
    for role in ("validation", "calibration"):
        if any(len(farms[role, "field", label]) < 2 for label in LABELS):
            raise ValueError("Insufficient farms per field class")
    return arms


def field_overlap(plan):
    """Count source overlap without publishing locations or reading reserve labels."""
    audit(plan)
    if plan["domain"] != "crop":
        raise ValueError("Expected a tomato plan")
    rows = [r for r in plan["rows"] if r["split"] != "locked"]
    _check_lineage(rows)
    result = {}
    for role in ("train", "validation", "calibration"):
        field = [row for row in rows if row["split"] == role
                 and plan["sources"][row["source"]]["setting"] == "field"]
        levels = {}
        for level in ("farm", "state"):
            sites = [{row[level] for row in field if row["label"] == label} for label in LABELS]
            total = Counter(key for group in sites for key in group)
            levels[level] = dict(total=len(total), single_label=sum(n == 1 for n in total.values()),
                                 shared=[[len(a & b) for b in sites] for a in sites])
        result[role] = levels
    return dict(label_order=list(LABELS), roles=result)

def preflight(plan, root):
    summary = verify_development(plan, root)
    arms = matched_arms(plan)
    summary.update(field_overlap=field_overlap(plan),
                   arm_hashes={k: split_hash(v) for k,v in arms.items()},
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
