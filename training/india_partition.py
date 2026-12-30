"""Curator-side deterministic partitions. No model outputs or reserve outcomes."""
from collections import Counter, defaultdict
import random

from guardian_ml.runtime import validate_labels
from .data import components
from .india_policy import GROUPS, DEVELOPMENT, check_source, audit


def _crop_assignment(blocks, sources, names, targets, rng, trials):
    """Propose whole farms using field plant counts. Never read reserve records."""
    from .india_crop import _check_lineage

    _check_lineage([row for block in blocks.values() for row in block])
    # Each farm belongs to exactly one connected block. Never let extra
    # controlled views satisfy a field quota, even on a shared farm.
    forced, field, sites, total, capacity = set(), {}, {}, Counter(), Counter()
    for key, block in blocks.items():
        if any(sources[r["source"]]["setting"] == "controlled" for r in block):
            forced.add(key)
        plants, farms = defaultdict(set), defaultdict(set)
        for r in block:
            if sources[r["source"]]["setting"] == "field":
                farms[r["label"]].add(r["farm"])
                plants[r["label"]].add(r["plant"])
        field[key] = {n:len(plants[n]) for n in names if plants[n]}
        sites[key] = {n:len(farms[n]) for n in field[key]}
        total.update(field[key])
        capacity.update(sites[key])
    free = sorted(set(blocks) - forced, key=lambda k:min(r["plant"] for r in blocks[k]))
    if any(capacity[n] < 6 or sum(sites[k].get(n, 0) for k in free) < 4 for n in names):
        raise ValueError("Insufficient field farms for two sites per class in each role")

    best, cost = None, float("inf")
    for _ in range(trials):
        choice = {}
        counts = [Counter() for _ in targets]
        farms = [Counter() for _ in targets]
        remaining = capacity.copy()
        rng.shuffle(free)
        for key in [*sorted(forced), *free]:
            remaining.subtract(sites[key])
            options = []
            for role in ([0] if key in forced else range(len(targets))):
                # Prune a choice if even all remaining farms could not fill
                # the deficits. Linked farms may still make a trial infeasible.
                if any(sum(max(0, 2 - assigned[n] - (n_sites if i == role else 0))
                           for i, assigned in enumerate(farms)) > remaining[n]
                       for n, n_sites in sites[key].items()):
                    continue
                change = 0.
                for n, size in field[key].items():
                    before = counts[role][n] / total[n] - targets[role]
                    change += (before + size / total[n])**2 - before**2
                options.append((change, rng.random(), role))
            if not options:
                break
            role = min(options)[2]
            choice[key] = role
            counts[role].update(field[key])
            farms[role].update(sites[key])
        else:
            error = sum((counts[i][n] / total[n] - target)**2
                        for i, target in enumerate(targets) for n in names)
            if error < cost:
                best, cost = choice, error
            if cost == 0:
                break
    if best is None:
        raise ValueError("No feasible field assignment found within search budget. Never split a group.")
    return best


def _other_assignment(blocks, names, targets, rng, trials):
    free = sorted(blocks)
    if len(free) < 2:
        raise ValueError("Need independent development groups")
    best, cost = None, float("inf")
    total = Counter(r["label"] for block in blocks.values() for r in block)
    for _ in range(trials):
        choice = dict(zip(free, rng.choices(range(3), weights=targets, k=len(free))))
        counts = Counter((choice[k], r["label"]) for k, block in blocks.items() for r in block)
        if any(counts[i,n] == 0 for i in range(3) for n in names):
            continue
        error = sum(abs(counts[i,n]/total[n]-target) for i,target in enumerate(targets) for n in names)
        if error < cost:
            cost, best = error, choice
    if best is None:
        raise ValueError("Insufficient disjoint class coverage. Never split a group.")
    return best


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
    targets = (0.60, 0.20, 0.20)
    rng = random.Random(2026)
    if domain == "crop":
        best = _crop_assignment(blocks, sources, names, targets, rng, trials)
    else:
        best = _other_assignment(blocks, names, targets, rng, trials)
    rows = [dict(row, split=DEVELOPMENT[best[root(i)]]) for i,row in enumerate(raw)]
    rows.extend(dict(r, split="locked") for r in reserve)
    return dict(domain=domain, labels=labels, sources=sources, rows=sorted(rows, key=lambda r:r["sha256"]))


def approved_partition(catalogue):
    """Only the reviewed assignment can reach extraction and training."""
    plan = propose(**catalogue)
    audit(plan)
    return plan
