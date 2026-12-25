"""External skin cohort preparation. No remote image download, fitting or app integration."""
import csv
from hashlib import sha256
from io import StringIO
import re

from guardian_ml.runtime import UNKNOWN
from .clinical_bench import write_rgb
from .data import components, fingerprint

URL = ("https://isic-archive.s3.amazonaws.com/dois/10.34970-587329/"
       "hospital-italiano-de-buenos-aires-skin-lesions-images-2019-2022.csv")
DIGEST = "77060346ee2df2b691b455ad0a7060ae9ef8cdb513573de84b90ce4829cecce0"
MAPPING = {"actinic keratosis": "ACK", "basal cell carcinoma": "BCC",
           "nevus": "NEV", "seborrheic keratosis": "SEK",
           "melanoma": UNKNOWN, "squamous cell carcinoma": UNKNOWN,
           "dermatofibroma": UNKNOWN, "vascular lesion": UNKNOWN,
           "solar lentigo": UNKNOWN, "lichenoid keratosis": UNKNOWN}


def select(rows):
    """One clinical view per person, ranked without using labels or image quality."""
    seen, chosen = set(), {}
    for r in rows:
        if r["image_type"] not in ("clinical: overview", "clinical: close-up"):
            continue
        key, patient = r["isic_id"], r["patient_id"].strip()
        if (not patient or not re.fullmatch(r"ISIC_[0-9]+", key) or key in seen
                or r["copyright_license"] != "CC-BY" or not r["attribution"].strip()
                or not r["lesion_id"].strip() or r["diagnosis"] not in MAPPING):
            raise ValueError("Invalid clinical provenance, identity or label")
        seen.add(key)
        rank = sha256(("2026/"+key).encode()).digest()
        if patient not in chosen or rank < chosen[patient][0]:
            chosen[patient] = rank, r
    selection = [r for _,r in sorted(chosen.values())]
    if len({r["lesion_id"] for r in selection}) != len(selection):
        raise ValueError("Lesion overlaps patient groups")
    return selection


def reserve(csv_bytes):
    if sha256(csv_bytes).hexdigest() != DIGEST:
        raise ValueError("Unexpected HIBA version")
    rows = select(csv.DictReader(StringIO(csv_bytes.decode("utf-8-sig"))))
    if len(rows) != 244 or {MAPPING[r["diagnosis"]] for r in rows} != set(MAPPING.values()):
        raise ValueError("Unexpected clinical cohort")
    return rows


def prepare_external(private_source, temp_root, development, reviewed):
    """Build the (root, subset) input to training.export.export after documented review.

    reviewed maps each selected ISIC ID to its approved SHA-256. The user of this
    function supplies a private, licensed original directory and retains attribution.
    """
    if temp_root.resolve() == private_source.resolve() or any(temp_root.iterdir()):
        raise ValueError("Empty separate temporary directory required")
    rows = reserve((private_source/"metadata.csv").read_bytes())
    if set(reviewed) != {r["isic_id"] for r in rows}:
        raise ValueError("Reviewed image inventory required")
    external = []
    for i, row in enumerate(rows):
        key = row["isic_id"]
        path = private_source/(key+".jpg")
        if path.is_symlink() or path.stat().st_size > 32_000_000:
            raise ValueError("Unexpected source image")
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != reviewed[key]:
            raise ValueError("Unreviewed external image")
        name = write_rgb(temp_root, i, raw, size=160)
        pixels, dhash = fingerprint(temp_root/name)
        external.append(dict(path=name, group=f"external-{i}", label=MAPPING[row["diagnosis"]],
                             pixels=pixels, dhash=dhash, split="external"))
    if any(len(family) != 1 for family in components(development+external)):
        raise ValueError("Overlapping patients or images")
    return temp_root, external
