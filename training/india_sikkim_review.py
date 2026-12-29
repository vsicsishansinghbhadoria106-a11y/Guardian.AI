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


def review(worksheet=None):
    spec = RELEASES["sikkim"]
    path = CACHE/"sikkim-v3"/spec.name
    verify_local(path, spec)
    rows = [_observation(folder, raw) for folder, raw in _sikkim(path)]
    report, flags = screen(rows)
    if worksheet is not None:
        requests = [dict(sha256=key, review_alongside=sorted(peers),
                         farm=None, plant=None, session=None, parent=None,
                         reference_label=None, pathology_review=None, capture_evidence=None)
                    for key, peers in sorted(flags.items())]
        with worksheet.open("x", encoding="utf8") as stream:
            json.dump(dict(source=spec.doi, archive_sha256=spec.sha256, requests=requests),
                      stream, indent=2)
    return report


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--worksheet", action="store_true",
                     help="Create a private, unlabelled evidence request once. Never overwrites.")
    try:
        print(json.dumps(review(REVIEW if cli.parse_args().worksheet else None), sort_keys=True))
    except FileExistsError:
        raise SystemExit("Preserved existing review. Omit --worksheet to rerun counts.") from None
