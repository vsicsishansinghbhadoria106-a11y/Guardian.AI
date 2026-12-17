"""Source-aware, duplicate-aware splits. Model selection never reads test pixels."""
from collections import Counter, defaultdict
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

from guardian_ml.runtime import UNKNOWN, digest, validate_labels
from .plantvillage import CLASSES, REVISION, prepare


def fingerprint(path):
    with Image.open(path) as src:
        if src.width * src.height > 16_000_000 or getattr(src, "is_animated", False):
            raise ValueError("Unsupported research image")
        img = ImageOps.exif_transpose(src).convert("RGB")
        exact = digest(str(img.size).encode() + img.tobytes())
        a = np.asarray(img.convert("L").resize((9, 8), Image.Resampling.LANCZOS))
        dhash = int.from_bytes(np.packbits(a[:, 1:] > a[:, :-1]).tobytes(), "big")
        return exact, dhash


def components(rows):
    """Join shared source groups, exact pixels and all dHash pairs at distance <= 4."""
    parent = list(range(len(rows)))
    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    buckets, groups, exact = defaultdict(list), {}, {}
    for i, row in enumerate(rows):
        group, sha, key = row["group"], row["pixels"], row["dhash"]
        for j in (groups.setdefault(group, i), exact.setdefault(sha, i)):
            parent[root(i)] = root(j)
        # Five disjoint bands guarantee a shared band for <=4 differing bits.
        for shift in range(0, 64, 13):
            bucket = buckets[shift, (key >> shift) & 8191]
            for j in bucket:
                if (key ^ rows[j]["dhash"]).bit_count() <= 4:
                    parent[root(i)] = root(j)
            bucket.append(i)
    linked = defaultdict(list)
    for i, row in enumerate(rows):
        linked[root(i)].append(row)
    return list(linked.values())


def build_splits(root, items, labels, seed=2026):
    """items use source-prefixed patient/leaf/observation IDs and relative paths."""
    labels = validate_labels(list(labels))
    rows = []
    paths = set()
    for item in sorted(items, key=lambda x: x["path"]):
        path = (root / item["path"]).resolve()
        if not path.is_relative_to(root.resolve()) or path in paths:
            raise ValueError("Duplicate or unsafe path")
        paths.add(path)
        if not item.get("group", "").strip() or item["label"] not in labels:
            raise ValueError("Missing group or invalid label")
        if item["pool"] not in ("train", "test", "external"):
            raise ValueError("Unknown source partition")
        sha, dhash = fingerprint(path)
        rows.append(dict(item, pixels=sha, dhash=dhash))
    folds = defaultdict(list)
    kept = []
    excluded = Counter()
    for linked in components(rows):
        # Discard ambiguous components instead of moving official test examples into training.
        if len({(r["pool"], r["label"]) for r in linked}) != 1:
            excluded["conflicting_group"] += len(linked)
            continue
        distinct = {r["pixels"]: r for r in linked}
        excluded["exact_repeats"] += len(linked) - len(distinct)
        token = digest((str(seed) + min(distinct)).encode())
        for r in distinct.values():
            r["cluster"] = token
        if linked[0]["pool"] == "train":
            folds[linked[0]["label"]].append((token, list(distinct.values())))
        else:
            kept.extend(dict(r, split=r["pool"]) for r in distinct.values())
    for name in labels:
        groups = sorted(folds[name])
        if len(groups) < 5:
            raise ValueError("Insufficient independent groups for " + name)
        n = max(1, round(len(groups) * .15))
        for i, (_, members) in enumerate(groups):
            split = "validation" if i < n else "calibration" if i < 2 * n else "train"
            kept.extend(dict(r, split=split) for r in members)
    audit(kept, labels)
    return sorted(kept, key=lambda r: r["path"]), dict(excluded)


def audit(rows, labels):
    for split in ("train", "validation", "calibration", "test"):
        if {r["label"] for r in rows if r["split"] == split} != set(labels):
            raise ValueError("Class missing from " + split)
    if len({r["pixels"] for r in rows}) != len(rows):
        raise ValueError("Exact duplicate")
    if any(len({r["split"] for r in group}) != 1 for group in components(rows)):
        raise ValueError("Group or near-duplicate leakage")


def split_hash(rows):
    return digest(json.dumps(rows, sort_keys=True, separators=(",", ":")).encode())


def inventory(root):
    leaf_map = json.loads((root / "leaf-map.json").read_text())
    records, missing = [], Counter()
    for pool in ("train", "test"):
        for line in (root / f"color_{pool}.txt").read_text(encoding="utf8").splitlines():
            relative = Path(line)
            category = relative.parent.name
            if category not in CLASSES:
                continue
            stem = relative.stem.split("___")[-1].split("copy")[0].strip().lower()
            matches = [v for v in leaf_map.get(stem, []) if v.startswith(category + ":::")]
            if len(matches) != 1:
                missing[category] += 1
                continue
            records.append(dict(path=line, group="pv:" + matches[0], label=CLASSES[category], pool=pool))
    return records, dict(missing)


def tomato(root):
    root = prepare(root)
    records, missing = inventory(root)
    labels = ["early_blight", "late_blight", "healthy", UNKNOWN]
    rows, exclusions = build_splits(root, records, labels)
    info = dict(revision=REVISION, unmapped=missing, excluded=exclusions,
                split_sha256=split_hash(rows), labels=labels,
                counts={s: dict(Counter(r["label"] for r in rows if r["split"] == s))
                        for s in ("train", "validation", "calibration", "test")})
    return rows, info


if __name__ == "__main__":
    import sys
    folder = Path(sys.argv[1])
    data, details = tomato(folder)
    (folder / "splits.json").write_text(json.dumps(data), encoding="utf8")
    (folder / "audit.json").write_text(json.dumps(details, indent=2))
    print(json.dumps(details, indent=2))
