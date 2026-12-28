"""Can a simple colour rule separate crop capture settings on unseen training farms?"""
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import numpy as np
from PIL import Image

from .cohorts import LABELS
from .data import components, fingerprint, split_hash
from .field_fit import preprocess
from .india_crop import matched_arms
from .india_policy import GROUPS
from .source_probe import project, summarize_pixels


def _blocks(rows):
    """Keep transitive links, even through training frames excluded from the two arms."""
    parents = {r["sha256"]: r["sha256"] for r in rows}

    def root(x):
        while x != parents[x]:
            parents[x] = parents[parents[x]]
            x = parents[x]
        return x

    seen = {}
    for row in rows:
        key = row["sha256"]
        for field in GROUPS["crop"]:
            first = seen.setdefault((field, row[field]), key)
            parents[root(key)] = root(first)
    for family in components([dict(r, group=r["parent"], dhash=int(r["dhash"], 16)) for r in rows]):
        for row in family:
            parents[root(row["sha256"])] = root(family[0]["sha256"])
    return {k: root(k) for k in parents}


def _extract(root, row):
    key = row["sha256"]
    path = (root/key).resolve(strict=True)
    if path.parent != root or path.name != key or not 0 < path.stat().st_size <= 32_000_000:
        raise ValueError("Invalid training original")
    data = path.read_bytes()
    if sha256(data).hexdigest() != key:
        raise ValueError("Changed training original")
    with Image.open(BytesIO(data)) as image:
        if image.width*image.height > 16_000_000 or getattr(image, "is_animated", False):
            raise ValueError("Unsupported training photograph")
        model = image.getexif().get(272)
        if not isinstance(model, str) or model.strip().casefold() in ("", "unknown", "none", "n/a"):
            return None
        x = preprocess(image, 160)[0]
    if fingerprint(BytesIO(data)) != (row["pixels"], int(row["dhash"], 16)):
        raise ValueError("Changed training fingerprint")
    return " ".join(model.casefold().split()), summarize_pixels(x)


def run(plan, root):
    """Only approved training files. Keep camera names and individual features private."""
    arms = matched_arms(plan)  # enforces eligibility, pin, farm counts and duplicate rules
    root = Path(root).resolve(strict=True)
    rows = [r for r in plan["rows"] if r["split"] == "train"]
    blocks = _blocks(rows)
    selected = set(arms["controlled"]) | set(arms["field"])
    buckets, vectors = defaultdict(lambda: [[], []]), {}
    missing = 0
    for row in sorted(rows, key=lambda r: r["sha256"]):
        key = row["sha256"]
        if key not in selected or row["label"] not in LABELS[:-1]:
            continue
        value = _extract(root, row)
        if value is None:
            missing += 1
            continue
        camera, vectors[key] = value
        index = int(plan["sources"][row["source"]]["setting"] == "field")
        buckets[row["label"], row["state"], camera][index].append(key)
    pairs = [(label, a, b) for (label, _, _), (left, right) in sorted(buckets.items())
             for a, b in zip(left, right)]
    counts = Counter(label for label, _, _ in pairs)
    if any(counts[k] < 2 for k in LABELS[:-1]):
        raise ValueError("Insufficient label, state and camera overlap for a matched comparison")
    features = np.array([[vectors[a], vectors[b]] for _, a, b in pairs])
    units = [{blocks[a], blocks[b]} for _, a, b in pairs]
    folds = defaultdict(list)
    for i, unit in enumerate(units):
        folds[frozenset(unit)].append(i)
    correct = Counter()
    smallest = len(pairs)
    for held, test in folds.items():
        fit = [i for i, unit in enumerate(units) if held.isdisjoint(unit)]
        if {pairs[i][0] for i in fit} != set(LABELS[:-1]):
            raise ValueError("Cannot hold out related farms without losing a class")
        smallest = min(smallest, len(fit))
        for region, name in enumerate(("border", "center")):
            report = project(features[fit, :, region], features[test, :, region])
            correct[name] += report["control"] + report["field"]
    return dict(task="capture_setting_only", pairs=len(pairs), pairs_by_label=counts,
                missing_camera=missing, unmatched=len(vectors)-2*len(pairs),
                folds=len(folds), minimum_fit_pairs=smallest, pair_digest=split_hash(pairs),
                correct=correct, total=2*len(pairs),
                balanced_accuracy={k: v/(2*len(pairs)) for k, v in correct.items()})


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("training_store", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(json.loads(args.plan.read_text(encoding="utf8")), args.training_store),
                     sort_keys=True))
