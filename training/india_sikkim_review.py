"""Local Sikkim v3 capture review. Photo times suggest enquiries, never plant IDs.

Chettri et al., doi:10.17632/4wz7zbk635.3, CC BY 4.0.
No raw times, camera names, labels or paths in the public report.
"""
from datetime import datetime
from hashlib import sha256
from io import BytesIO
from itertools import combinations
import json
from pathlib import Path

from PIL import Image

from .india_mendeley import CACHE, RELEASES, verify_local
from .india_tomato_qc import _sikkim

WINDOWS = (5, 30, 120, 600)
REVIEW = Path(".local/india-catalogues/sikkim-v3/review.json")


def _observation(folder, raw):
    with Image.open(BytesIO(raw)) as image:
        exif = image.getexif()
        camera = exif.get(272)
        # Modification time or filesystem mtime is not evidence of capture.
        stamp = exif.get_ifd(34665).get(36867)
    camera = " ".join(camera.casefold().split()) if isinstance(camera, str) else ""
    if camera in {"unknown", "none", "n/a"}:
        camera = ""
    try:
        when = datetime.strptime(stamp, "%Y:%m:%d %H:%M:%S")
    except (ValueError, TypeError):
        when = None
    return dict(key=sha256(raw).hexdigest(), camera=camera, when=when, folder=folder)


def screen(rows):
    """Direct pairs only. No transitive peer or independence inference."""
    if not rows or len({r["key"] for r in rows}) != len(rows):
        raise ValueError("Empty or repeated source file")
    timed = [r for r in rows if r["when"] and r["camera"]]
    pairs = [(a, b, abs((a["when"] - b["when"]).total_seconds()))
             for a, b in combinations(timed, 2) if a["camera"] == b["camera"]]
    counts = {}
    for window in WINDOWS:
        hits = [(a, b) for a, b, delta in pairs if delta <= window]
        counts[str(window)] = dict(pairs=len(hits),
                                   photos=len({r["key"] for pair in hits for r in pair}),
                                   different_folders=sum(a["folder"] != b["folder"] for a, b in hits))
    flags = {r["key"]: [] for r in rows}
    for a, b, delta in pairs:
        if delta <= 30:
            flags[a["key"]].append(b["key"])
            flags[b["key"]].append(a["key"])
    report = dict(files=len(rows), usable=len(timed), unavailable=len(rows)-len(timed),
                  camera_model_tags=len({r["camera"] for r in timed}),
                  local_dates=len({r["when"].date() for r in timed}),
                  windows_seconds=counts, verified_plant_groups=0, training_authorized=False)
    return report, flags


def _snapshot(spec):
    path = CACHE/"sikkim-v3"/spec.name
    verify_local(path, spec)
    rows = [_observation(folder, raw) for folder, raw in _sikkim(path)]
    return screen(rows)


def review(worksheet=None):
    spec = RELEASES["sikkim"]
    report, flags = _snapshot(spec)
    if worksheet is not None:
        requests = [dict(sha256=key, review_alongside=sorted(peers),
                         farm=None, plant=None, session=None, parent=None,
                         reference_label=None, pathology_review=None, capture_evidence=None)
                    for key, peers in sorted(flags.items())]
        with worksheet.open("x", encoding="utf8") as stream:
            json.dump(dict(source=spec.doi, archive_sha256=spec.sha256, requests=requests),
                      stream, indent=2)
    return report


def _unique(pairs):
    values = dict(pairs)
    if len(values) != len(pairs):
        raise ValueError("Duplicate worksheet field")
    return values


def check(worksheet=REVIEW):
    """Reconcile private source evidence. No approval, split or image-level output."""
    from guardian_ml.runtime import read_bounded
    from .cohorts import LABELS
    from .farm_audit import IDENTITIES, _hex
    from .india_crop import _check_lineage

    spec = RELEASES["sikkim"]
    form = json.loads(read_bounded(worksheet, 1_000_000), object_pairs_hook=_unique)
    if (not isinstance(form, dict) or set(form) != {"source", "archive_sha256", "requests"}
            or form["source"] != spec.doi or form["archive_sha256"] != spec.sha256
            or not isinstance(form["requests"], list)):
        raise ValueError("Expected the private Sikkim v3 worksheet")

    _, flags = _snapshot(spec)
    seen, evidence = set(), set()
    linked, complete = [], []
    labels = {}
    required = {"sha256", "review_alongside", *IDENTITIES, "reference_label",
                "pathology_review", "capture_evidence"}
    for row in form["requests"]:
        if not isinstance(row, dict) or set(row) != required:
            raise ValueError("Unexpected evidence fields")
        key = row["sha256"]
        if (not _hex(key) or key not in flags or key in seen
                or row["review_alongside"] != sorted(flags[key])):
            raise ValueError("Changed photograph or peer list")
        seen.add(key)
        label = row["reference_label"]
        if label is not None and label not in LABELS:
            raise ValueError("Unresolved labels must remain empty")
        if (label is None) != (row["pathology_review"] is None):
            raise ValueError("A reference label requires its pathology record")
        for field in ("capture_evidence", "pathology_review"):
            ref = row[field]
            if ref is not None:
                if not _hex(ref) or ref in flags or ref == spec.sha256:
                    raise ValueError("Invalid source evidence reference")
                evidence.add(ref)
        if any(row[k] is not None for k in IDENTITIES) or row["capture_evidence"] is not None:
            if row["capture_evidence"] is None or not all(_hex(row[k]) for k in IDENTITIES):
                raise ValueError("Need all pseudonymous capture groups and supporting record")
            linked.append(dict(row, state="SK"))
            if label is not None:
                if labels.setdefault(row["plant"], label) != label:
                    raise ValueError("Conflicting references for one plant")
                complete.append(row)
    if seen != set(flags):
        raise ValueError("Missing worksheet photographs")
    _check_lineage(linked)

    # These documents are opaque. A digest match cannot assess their contents.
    directory = worksheet.parent / "evidence"
    if evidence and directory.resolve() != worksheet.parent.resolve() / "evidence":
        raise ValueError("Evidence must stay beside the private worksheet")
    for ref in sorted(evidence):
        data = read_bounded(directory / ref, 8_000_000)
        if sha256(data).hexdigest() != ref:
            raise ValueError("Evidence checksum mismatch")
    counts = {}
    for label in LABELS:
        subset = [r for r in complete if r["reference_label"] == label]
        counts[label] = dict(photos=len(subset), plants=len({r["plant"] for r in subset}),
                             farms=len({r["farm"] for r in subset}))
    return dict(files=len(seen), linked_captures=len(linked), documents=len(evidence),
                with_reference=sum(r["reference_label"] is not None for r in form["requests"]),
                complete_records=len(complete), pending=len(seen)-len(complete),
                submitted_counts=counts, verified_plant_groups=0, training_authorized=False)


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--worksheet", action="store_true",
                      help="Create a private, unlabelled evidence request once. Never overwrites.")
    mode.add_argument("--check", action="store_true",
                      help="Read the local worksheet and evidence. Report aggregate completeness only.")
    args = cli.parse_args()
    try:
        result = check() if args.check else review(REVIEW if args.worksheet else None)
        print(json.dumps(result, sort_keys=True))
    except FileExistsError:
        raise SystemExit("Preserved existing review. Omit --worksheet to rerun counts.") from None
    except (OSError, ValueError, RecursionError):
        raise SystemExit("Check the local source archive, worksheet and evidence. No records approved.") from None
