"""Offline, aggregate-only checks for the reviewed India wildlife QC snapshots."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

from .data import split_hash
from .india_wildlife import ALLOWED, TAXA, previous, verify_snapshot

BATCHES = {"gbif-qc": (1, 2), "gbif-extension": (3, 4), "gbif-range": (5, 6),
           "gbif-lookalikes": (7,), "gbif-additional": (8,)}
RIGHTS = dict(zip(ALLOWED, ("CC-BY-4.0", "CC0-1.0")))


def check_batch(entry, rows, size, original_hashes):
    """Bind private medium files and intake receipts to the committed aggregate evidence."""
    if (entry["allowed_roles"] or entry["training_ready"] or entry["independent_ready"]
            or entry["verified_independent_groups"] or entry["domain"] != "reptile"
            or entry["license"] != "GBIF" or entry["country"] != "IN"):
        raise ValueError("Expected a closed India wildlife QC entry")
    if (not rows or entry["verified_copies"] != len(rows) or entry["verified_originals"] != len(rows)
            or entry["bytes"] != size
            or entry["medium_snapshot_sha256"] != split_hash(sorted(r["sha"] for r in rows))):
        raise ValueError("Snapshot count, bytes or digest mismatch")
    for source, field in (("taxon", "distribution"), ("state", "states"),
                          ("license", "media_licenses"), ("record_license", "record_licenses")):
        counts = Counter(RIGHTS[r[source]] if source.endswith("license") else r[source] for r in rows)
        if dict(counts) != entry[field]:
            raise ValueError("Snapshot breakdown mismatch")
    if entry["id"] == "gbif-qc":
        # The first 17 originals were verified together later. Only the batch
        # digest survives. Never claim to reproduce it from the medium renditions.
        if any("original_sha" in r or "original_size" in r for r in rows):
            raise ValueError("Review changes to the legacy receipt format")
        return 0
    ids = set()
    for row in rows:
        sha = row.get("original_sha")
        if (not isinstance(sha, str) or not re.fullmatch("[a-f0-9]{64}", sha)
                or sha in ids or sha in original_hashes or type(row.get("original_size")) is not int
                or not 0 < row["original_size"] <= 20_000_000):
            raise ValueError("Missing or repeated original receipt")
        ids.add(sha)
    if (split_hash(sorted(ids)) != entry["original_snapshot_sha256"]
            or sum(r["original_size"] for r in rows) != entry["original_bytes"]):
        raise ValueError("Original receipt total or digest mismatch")
    original_hashes.update(ids)
    return len(ids)


def coverage(rows):
    """Report geographic breadth without rare-species locations, people or IDs."""
    per_species = Counter()
    regions = defaultdict(set)
    for row in rows:
        name = row["taxon"]
        if name not in TAXA or not row["state"]:
            raise ValueError("Unreviewed species or missing region")
        per_species[name] += 1
        regions[name].add(row["state"])
    if not per_species:
        raise ValueError("Missing wildlife intake")
    return dict(photographs=len(rows), species=len(per_species), per_species=per_species,
                regions=len(set().union(*regions.values())),
                species_by_region_count=Counter(map(len, regions.values())),
                species_with_one_image=sum(n == 1 for n in per_species.values()),
                training_authorized=False, independent_authorized=False)


def review():
    inventory = json.loads(Path(__file__).with_name("india_inventory.json").read_text(encoding="utf8"))
    entries = {r["id"]: r for r in inventory["datasets"] if r["domain"] == "reptile"
               and r["license"] == "GBIF" and r["verified_copies"]}
    if set(entries) != set(BATCHES):
        raise ValueError("New or missing intake batch")
    root = Path(".local/india-intake")
    seen, hashes = previous(Path("data"))
    verified, all_rows, originals = 0, [], set()
    for key, ids in BATCHES.items():
        rows, size = [], 0
        for number in ids:
            folder = root / f"review-{number:02d}"
            summary = verify_snapshot(folder, seen, hashes)
            size += summary["bytes"]
            rows.extend(json.loads((folder/"attribution.json").read_text(encoding="utf8")))
        verified += check_batch(entries[key], rows, size, originals)
        all_rows.extend(rows)
    return dict(coverage(all_rows), original_receipts_checked=verified,
                aggregate_only_receipts=len(all_rows)-verified,
                original_bytes_refetched=False)


if __name__ == "__main__":
    print(json.dumps(review(), sort_keys=True))
