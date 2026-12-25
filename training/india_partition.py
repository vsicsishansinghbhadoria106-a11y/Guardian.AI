"""Curator-side deterministic partitions. No model outputs or reserve outcomes."""
from collections import Counter, defaultdict
import random

from guardian_ml.runtime import validate_labels
from .data import components
from .india_policy import GROUPS, DEVELOPMENT, check_source, audit


def propose(domain, labels, sources, originals, reserve, trials=128):
    """Assign linked development units, never pick an independent test from development."""
    names = validate_labels(labels)
    if not reserve or not originals or domain not in GROUPS:
        raise ValueError("A separate custodian reserve and development records are mandatory")
    for key, src in sources.items():
        check_source(domain, key, src)
    for rows, scope in ((originals, "development"), (reserve, "locked")):
        for row in rows:
            if "split" in row or sources[row["source"]]["scope"] != scope:
                raise ValueError("Unexpected prior assignment or scope")
            if scope == "locked" and ("label" in row or "path" in row):
                raise ValueError("Exposed reserve data")
    raw = sorted(originals, key=lambda r: r["sha256"])
    if len({r["sha256"] for r in raw}) != len(raw) or len({r["pixels"] for r in raw}) != len(raw):
        raise ValueError("Remove repeated originals before partitioning")
    parent = list(range(len(raw)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i, j):
        parent[root(i)] = root(j)

    seen = {}
    fingerprints = []
    for i, row in enumerate(raw):
        if row["label"] not in names:
            raise ValueError("Invalid development class")
        for field in GROUPS[domain]:
            kind = "person" if field in ("observer", "creator") else field
            union(i, seen.setdefault((kind, row[field]), i))
        fingerprints.append(dict(index=i, pixels=row["pixels"], group=row["sha256"],
                                 dhash=int(row["dhash"], 16)))
    for family in components(fingerprints):
        if len({raw[x["index"]]["label"] for x in family}) != 1:
            raise ValueError("Inconsistent near-duplicate labels")
        for r in family:
            union(family[0]["index"], r["index"])
    blocks = defaultdict(list)
    for i, row in enumerate(raw):
        blocks[root(i)].append(row)
    forced = set()
    if domain == "crop":
        forced = {k for k,v in blocks.items()
                  if any(sources[r["source"]]["setting"] == "controlled" for r in v)}
    free = sorted(set(blocks)-forced)
    if len(free) < 2:
        raise ValueError("Need independent development groups")
    targets = (0.60, 0.20, 0.20)
    rng = random.Random(2026)
    best, cost = None, float("inf")
    total = Counter(r["label"] for r in raw)
    for _ in range(trials):
        choice = dict.fromkeys(forced, 0)
        choice.update(zip(free, rng.choices(range(3), weights=targets, k=len(free))))
        counts = Counter()
        farms = defaultdict(set)
        for k, block in blocks.items():
            for r in block:
                pair = choice[k], r["label"]
                counts[pair] += 1
                if domain == "crop":
                    farms[pair].add(r["farm"])
        if any(counts[i,n] == 0 for i in range(3) for n in names):
            continue
        if domain == "crop" and any(len(farms[i,n]) < 2 for i in (1,2) for n in names):
            continue
        error = sum(abs(counts[i,n]/total[n]-target) for i,target in enumerate(targets) for n in names)
        if error < cost:
            cost, best = error, choice
    if best is None:
        raise ValueError("Insufficient disjoint class coverage. Never split a group.")
    rows = [dict(row, split=DEVELOPMENT[best[root(i)]]) for i,row in enumerate(raw)]
    rows.extend(dict(r, split="locked") for r in reserve)
    return dict(domain=domain, labels=labels, sources=sources, rows=sorted(rows, key=lambda r:r["sha256"]))


def approved_partition(catalogue):
    """Only the reviewed assignment can reach extraction and training."""
    plan = propose(**catalogue)
    audit(plan)
    return plan
