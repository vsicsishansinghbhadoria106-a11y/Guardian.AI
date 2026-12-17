"""Recheck the public GBIF occurrence keys. One entire taxon is reserved as unseen."""
from pathlib import Path
import json
import time
from urllib.request import urlopen

from guardian_ml.runtime import UNKNOWN, digest
from .fit import Experiment, compare, dump, experiment_dir
from .wildlife import SOURCE, ALLOWED, TAXA, eligible, download
from .data import build_splits
from .export import export

LABELS = ("Psammophilus dorsalis", "Eutropis carinata", UNKNOWN)
UNSEEN = "Hemidactylus frenatus"
KNOWN_NEGATIVE = "Calotes versicolor"


def records(credits):
    result, used = [], set()
    for species in LABELS[:2] + (KNOWN_NEGATIVE, UNSEEN):
        sample = sorted((r for r in credits if r["taxon"] == species), key=lambda r:r["group"])
        if not sample:
            raise ValueError("Missing species")
        for i, row in enumerate(sample):
            if row["group"] in used or row["license"] not in ALLOWED or not row["author"]:
                raise ValueError("Repeated observer or missing permission")
            used.add(row["group"])
            hold = species == UNSEEN or (species in LABELS[:2] and i % 5 == 0)
            result.append(dict(path=row["path"], group=row["group"], label=TAXA[species],
                               pool="test" if hold else "train"))
    if len(result) != len(credits):
        raise ValueError("Unexpected taxon")
    return result


def acquire(root, use_cache=False):
    root.mkdir(parents=True, exist_ok=True)
    pinned = json.loads(Path(__file__).with_name("gbif_snapshot.json").read_text())
    credits = root/"attribution.json"
    old = {r["gbif"]:r for r in json.loads(credits.read_text(encoding="utf8"))} if credits.exists() else {}
    approved = []
    for key, sha in pinned:
        if not key.isdigit() or len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
            raise ValueError("Invalid source key")
        path = root / (sha+".jpg")
        if use_cache:
            row = old[key]
        else:
            time.sleep(1.05)
            with urlopen("https://api.gbif.org/v1/occurrence/"+key,timeout=50) as f:
                occurrence = json.load(f)
            row = eligible(occurrence, occurrence.get("species"))
            if (not row or occurrence["datasetKey"] != SOURCE or row["gbif"] != key
                    or row["taxon"] not in TAXA):
                raise ValueError("Occurrence permission, taxonomy or source changed")
            if not path.exists():
                photo = download(row)
                if digest(photo) != sha:
                    raise ValueError("Source photo changed")
                path.write_bytes(photo)
            row["path"] = path.name
        if row["path"] != path.name or digest(path.read_bytes()) != sha:
            raise ValueError("Changed cache")
        approved.append(row)
    if len(approved) != 96:
        raise ValueError("Incomplete fixed study")
    items = records(approved)
    if not use_cache:
        dump(credits, approved)
    return build_splits(root, items, LABELS)


def run(root, save, use_cache=False):
    cfg = Experiment("reptile", "GBIF "+SOURCE+" frozen 96, gecko held out", "CC BY 4.0 or CC0 per photo",
                     LABELS, size=160, batch=8)
    rows, exclusions = acquire(root, use_cache)
    folder = experiment_dir(save, cfg, rows)
    dump(folder/"exclusions.json", exclusions)
    winner = compare(root, rows, cfg, folder, names=("MobileNetV3Small",))
    if not (folder/"fp32"/"manifest.json").exists():
        export(root, rows, cfg, folder, winner, int8=False)
    return folder
