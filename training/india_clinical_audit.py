"""Local-only cross-study leakage check for anonymous clinical catalogues.

Accepts no diagnoses, paths or raw names. No network, image or test outcome IO.
"""
from collections import defaultdict
import json
from pathlib import Path

from .data import components, split_hash
from .farm_audit import _hex
from .india_policy import CLINICAL, ROLES

KEYS = ("patient", "site", "visit", "sequence")
FIELDS = {*KEYS, "pixels", "dhash", "role", "study", "domain"}
STUDIES = ("framing", "condition", "history")


def review(entries):
    """One custodian pseudonym scheme must span both tasks and previously seen sources."""
    if not isinstance(entries, list) or not entries:
        raise ValueError("Missing linkage ledger")
    used, groups, families = {}, defaultdict(set), []
    domains, photos, links = set(), set(), {}
    for row in entries:
        if not isinstance(row, dict) or set(row) != FIELDS:
            raise ValueError("Linkage fields only. Do not include outcomes or identifiers.")
        role, task, domain = row["role"], row["study"], row["domain"]
        if (domain not in CLINICAL or task not in STUDIES or role not in (*ROLES, "exposed")
                or (task == "history") != (role == "exposed")
                or task == "framing" and domain != "oral"
                or any(not _hex(row[k]) for k in (*KEYS,"pixels")) or not _hex(row["dhash"],16)):
            raise ValueError("Invalid clinical linkage entry")
        domains.add(domain)
        if len(domains) != 1:
            raise ValueError("Run a separate history and condition audit for each clinical domain")
        if (task, row["pixels"]) in photos:
            raise ValueError("Repeated clinical photograph within a study")
        photos.add((task, row["pixels"]))
        # The same photo may legitimately be used in both framing and condition
        # research in the same role. It must still describe the same encounter.
        for field, parent in (("pixels", "dhash"), ("pixels", "sequence"),
                              ("sequence", "visit"),
                              ("visit", "patient"), ("visit", "site")):
            if links.setdefault((field, row[field], parent), row[parent]) != row[parent]:
                raise ValueError("Inconsistent clinical "+field+" linkage")
        for field in KEYS:
            pair = field, row[field]
            if used.setdefault(pair, role) != role:
                raise ValueError("Cross-study boundary conflict in "+field)
        groups[task].add(row["patient"])
        families.append(dict(group=row["pixels"], pixels=row["pixels"],
                             dhash=int(row["dhash"],16), role=role, patient=row["patient"]))
    for family in components(families):
        if len({r["role"] for r in family}) > 1:
            raise ValueError("Clinical photo family crosses roles")
        # A dHash match can be coincidental. Inconsistent subject links need
        # custodian review even if every photo is assigned to the same role.
        if len({r["patient"] for r in family}) > 1:
            raise ValueError("Possible clinical photo family spans patients. Review locally.")
    if not groups["condition"] or not groups["history"]:
        raise ValueError("Need current and prior research inventories")
    # Counts below ten are suppressed, including exact overlap counts.
    def coarsen(n):
        return n if n >= 10 else "<10"

    return dict(domain=domains.pop(), ledger_sha256=split_hash(sorted(entries, key=split_hash)),
                linked_framing=coarsen(len(groups["condition"] & groups["framing"])),
                condition_participants=coarsen(len(groups["condition"])),
                training_authorized=False)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("local_catalogue", type=Path)
    args = parser.parse_args()
    print(json.dumps(review(json.loads(args.local_catalogue.read_text(encoding="utf8")))))
