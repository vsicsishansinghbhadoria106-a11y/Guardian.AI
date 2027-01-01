"""India-only research intake. No network, fitting, test reader or release switch."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from types import MappingProxyType

from guardian_ml.runtime import validate_labels
from .cohorts import LABELS, variants
from .data import components, fingerprint, split_hash
from .farm_audit import DEVELOPMENT, IDENTITIES, OLD, _hex, _token

# Reviewed code change required. Pins bind source evidence, label order, roles,
# every file and the custodian's outcome-free reserve inventory in a single plan.
APPROVED = MappingProxyType({})
STATES = frozenset(("AN AP AR AS BR CH CG DH DL GA GJ HR HP JK JH KA KL LA LD MP MH "
                    "MN ML MZ NL OD PY PB RJ SK TN TS TR UP UK WB").split())
CLINICAL = ("skin", "oral")
GROUPS = {"crop": IDENTITIES, "reptile": ("observer", "creator", "observation", "sequence"),
          **{d: ("patient", "visit", "site", "sequence") for d in CLINICAL}}
HASHES = {"rights", "location", "provenance", "annotation", "exclusion_review"}
COMMON = {"collection", "country", "scope", "states", "identifier", "originals",
          "research_permitted", "license", *HASHES}
DENY = re.compile("25384149|25384150|23969985|23969986|barakvalley|assamoverlap")
ROLES = (*DEVELOPMENT, "locked")


def check_source(domain, key, source):
    if domain not in GROUPS or not isinstance(source, dict):
        raise ValueError("Invalid study")
    combined = json.dumps([key, source], sort_keys=True).casefold()
    if DENY.search(re.sub("[^a-z0-9]", "", combined)):
        raise ValueError("Quarantined collection")
    expected = COMMON | ({"consent", "ethics"} if domain in CLINICAL else set())
    if domain == "crop":
        expected.add("setting")
        if source.get("setting") not in ("field", "controlled"):
            raise ValueError("Missing crop capture setting")
    if domain == "oral":
        expected.add("task")
        if source.get("task") != "condition":
            raise ValueError("Anatomical view study cannot supply condition labels")
    if (not _token(key) or key in OLD or set(source) != expected
            or not _token(source["collection"]) or source["collection"] in OLD
            or not isinstance(source["identifier"], str) or not source["identifier"].startswith("https://")
            or source["scope"] not in ("development", "locked")
            or source["originals"] is not True or source["research_permitted"] is not True
            or source["license"] not in ("CC-BY-4.0", "CC0-1.0", "written-research-permission")
            or any(not _hex(source[h]) for h in HASHES | (expected & {"consent", "ethics"}))):
        raise ValueError("Missing source, permission or review evidence")
    states = source["states"]
    if (source["country"] != "IN" or not isinstance(states, list) or not states
            or not all(isinstance(x, str) and x in STATES for x in states)
            or len(states) != len(set(states))):
        raise ValueError("Unverified Indian collection location")


def audit(plan):
    """Validate the private catalogue. Never expose test labels, paths or groups."""
    if not isinstance(plan, dict) or set(plan) != {"domain", "labels", "sources", "rows"}:
        raise ValueError("Unexpected plan")
    domain, sources, rows = plan["domain"], plan["sources"], plan["rows"]
    if domain not in GROUPS or not isinstance(sources, dict) or not sources or not isinstance(rows, list):
        raise ValueError("Missing India study")
    labels = validate_labels(plan["labels"])
    if domain == "crop" and labels != LABELS:
        raise ValueError("Incorrect tomato label order")
    for key, src in sources.items():
        check_source(domain, key, src)

    groups = GROUPS[domain]
    primary = {"crop": "plant", "reptile": "observer"}.get(domain, "patient")
    units = {k: set() for k in ROLES}
    counts = {k: Counter() for k in DEVELOPMENT}
    boundaries, used, families = {}, set(), []
    fields = {"source", "state", "split", "sha256", "pixels", "dhash", "review", *groups}
    for row in rows:
        if not isinstance(row, dict) or row.get("split") not in ROLES:
            raise ValueError("Invalid partition")
        role = row["split"]
        locked = role == "locked"
        scope = "locked" if locked else "development"
        if set(row) != (fields if locked else fields | {"label"}):
            raise ValueError("Missing identities or exposed protected data")
        src = sources.get(row["source"])
        if not src or src["scope"] != scope or row["state"] not in src["states"]:
            raise ValueError("Source scope or geography mismatch")
        used.add(row["source"])
        if (not all(_hex(row[k]) for k in ("sha256", "pixels", "review", *groups))
                or not _hex(row["dhash"], 16)):
            raise ValueError("Missing grouped identity, review or fingerprint")
        for k in ("sha256", "pixels"):
            if (k, row[k]) in boundaries:
                raise ValueError("Duplicate file or decoded image")
            boundaries[k, row[k]] = role
        for field in groups:
            # One global pseudonym scheme across sources, including creator/observer swaps.
            key = ("person" if field in ("observer", "creator") else field, row[field])
            if boundaries.setdefault(key, role) != role:
                raise ValueError("Cross-partition " + field)
        for key in (("collection", src["collection"]), ("state", row["state"])):
            if boundaries.setdefault(key, scope) != scope:
                raise ValueError("Independent source or state reused")
        units[role].add(row[primary])
        if not locked:
            if row["label"] not in labels:
                raise ValueError("Unmapped label")
            counts[role][row["label"]] += 1
        families.append(dict(group=row.get("parent", row["sha256"]), pixels=row["pixels"],
                             dhash=int(row["dhash"], 16), split=role, label=row.get("label")))
    for family in components(families):
        if len({r["split"] for r in family}) > 1:
            raise ValueError("Cross-partition near duplicate")
        if len({r["label"] for r in family}) > 1:
            raise ValueError("Conflicting parent or near-duplicate labels")
    if used != set(sources) or not units["locked"] or any(set(c) != set(labels) for c in counts.values()):
        raise ValueError("Incomplete protected reserve, sources or development classes")
    pin = split_hash(dict(plan, rows=sorted(rows, key=lambda r: r["sha256"])))
    if APPROVED.get(domain) != pin:
        raise ValueError("No reviewed India plan pin for these exact inputs")
    return dict(plan_sha256=pin, domain=domain, development_counts=counts,
                groups={k: len(v) for k, v in units.items()}, group_unit=primary)


def _check_crop_views(views):
    """Screen connected photo families, including alternate orientations."""
    for family in components(views):
        if len({r["split"] for r in family}) > 1:
            raise ValueError("Cross-partition transformed photo candidate. Review originals.")
        if family[0]["split"] != "locked" and len({
                (r["plant"], r["farm"], r["label"], r["setting"]) for r in family}) > 1:
            raise ValueError("Conflicting transformed photo candidate. Review grouping and labels.")


def verify_development(plan, root):
    """Verify only the unmodified development originals in a private content store."""
    summary = audit(plan)
    root = Path(root).resolve(strict=True)
    crop = plan["domain"] == "crop"
    views = []
    for row in plan["rows"]:
        if row["split"] == "locked":
            # Reuse only outcome-free catalogue hashes. No reserve images or labels.
            if crop:
                views.append(dict(group=row["sha256"], pixels=row["pixels"],
                                  dhash=int(row["dhash"], 16), split="locked"))
            continue
        path = (root/row["sha256"]).resolve(strict=True)
        if path.parent != root or path.name != row["sha256"] or not 0 < path.stat().st_size <= 32_000_000:
            raise ValueError("Unsafe or oversized original")
        data = path.read_bytes()
        if sha256(data).hexdigest() != row["sha256"]:
            raise ValueError("Changed original")
        if fingerprint(BytesIO(data)) != (row["pixels"], int(row["dhash"], 16)):
            raise ValueError("Changed pixel fingerprint")
        if crop:
            setting = plan["sources"][row["source"]]["setting"]
            for dh in variants(BytesIO(data)) | {int(row["dhash"], 16)}:
                views.append(dict(group=row["sha256"], pixels=row["pixels"], dhash=dh,
                                  split=row["split"], farm=row["farm"], plant=row["plant"],
                                  label=row["label"], setting=setting))
    if crop:
        _check_crop_views(views)
    return summary


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--development", type=Path)
    args = parser.parse_args()
    study = json.loads(args.plan.read_text(encoding="utf8"))
    print(json.dumps(verify_development(study, args.development) if args.development else audit(study)))
