"""Audit an offline, curator-planned crop partition before acquiring any new photos.

No images, held-out labels, permissions or model results are fetched here. A passing
catalogue is only a consistency check on the supplied provenance and fingerprints.
"""
from collections import Counter
import json
from pathlib import Path
import re

from .cohorts import LABELS
from .data import components, split_hash


DEVELOPMENT = ("train", "validation", "calibration")
IDENTITIES = ("farm", "plant", "session", "parent")
FIELDS = {"source", "region", *IDENTITIES, "split", "sha256", "pixels", "dhash", "review"}
OLD = {"plantdoc", "plantvillage", "pv", "slif", "waykule", "olid", "olid-i", "oi", "openimages"}


def _token(value):
    return (isinstance(value, str) and re.fullmatch("[a-z0-9][a-z0-9_-]{0,95}", value)
            and value not in {"unknown", "na", "none", "missing", "null", "unverified"})


def _hex(value, n=64):
    return isinstance(value, str) and re.fullmatch(f"[0-9a-f]{{{n}}}", value)


def audit(sources, rows):
    """Reject overlaps instead of moving or relabelling observations after the split."""
    if not isinstance(sources, dict) or not isinstance(rows, list):
        raise ValueError("Expected a source ledger and a list of original frames")
    for key, info in sources.items():
        if (not _token(key) or key in OLD or not isinstance(info, dict)
                or set(info) != {"scope", "rights"}
                or info["scope"] not in ("development", "locked") or not _hex(info["rights"])):
            raise ValueError("Need a new source with reviewed rights and a fixed scope")

    boundaries = {}
    families = []
    counts = {r: Counter() for r in DEVELOPMENT}
    files, pixels, used = set(), set(), set()
    farms = {r: set() for r in (*DEVELOPMENT, "locked")}
    for row in rows:
        if not isinstance(row, dict) or row.get("split") not in (*DEVELOPMENT, "locked"):
            raise ValueError("Bad partition")
        role = row["split"]
        locked = role == "locked"
        scope = "locked" if locked else "development"
        if set(row) != (FIELDS if locked else FIELDS | {"label"}):
            raise ValueError("Unexpected metadata or exposed test label")
        if (not all(_token(row[k]) for k in ("source", "region", *IDENTITIES))
                or not all(_hex(row[k]) for k in ("sha256", "pixels", "review"))
                or not _hex(row["dhash"], 16)):
            raise ValueError("Missing provenance, review or fingerprint")
        source = row["source"]
        if source not in sources or sources[source]["scope"] != scope:
            raise ValueError("Source not admitted for this role")
        if row["sha256"] in files or row["pixels"] in pixels:
            raise ValueError("Repeated file or decoded image")
        files.add(row["sha256"])
        pixels.add(row["pixels"])
        used.add(source)
        farms[role].add(row["farm"])
        # Region is held out for final testing. Farms and derived IDs are disjoint throughout.
        for field in (*IDENTITIES, "region"):
            key = field, row[field]
            expected = scope if field == "region" else role
            if boundaries.setdefault(key, expected) != expected:
                raise ValueError("Cross-partition " + field)
        if not locked:
            if row["label"] not in LABELS:
                raise ValueError("Unsupported development label")
            counts[role][row["label"]] += 1
        families.append(dict(group=row["parent"], pixels=row["pixels"], dhash=int(row["dhash"], 16),
                             split=role, label=row.get("label")))

    if set(sources) != used or not farms["locked"] or any(set(c) != set(LABELS) for c in counts.values()):
        raise ValueError("Incomplete planned cohort or source inventory")
    for family in components(families):
        if len({r["split"] for r in family}) > 1:
            raise ValueError("Near duplicates across roles")
        if len({r["label"] for r in family}) > 1:
            raise ValueError("Conflicting related labels")
    return dict(inventory_sha256=split_hash([sources, sorted(rows, key=lambda r:r["sha256"])]),
                farm_counts={k: len(v) for k,v in farms.items()}, development_counts=counts,
                locked_count=sum(r["split"] == "locked" for r in rows))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", type=Path)
    data = json.loads(parser.parse_args().catalogue.read_text(encoding="utf8"))
    if not isinstance(data, dict) or set(data) != {"sources", "rows"}:
        raise ValueError("Unexpected fields in catalogue")
    print(json.dumps(audit(data["sources"], data["rows"]), indent=2))
