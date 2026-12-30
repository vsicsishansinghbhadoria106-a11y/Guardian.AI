"""Reproduce three public tomato catalogue checks. Never fetch photos or assign roles.

Digital Green, Crop Disease Expert Annotations, CC BY 4.0, Hugging Face.
Jain & Nain, doi:10.17632/m4m6j2tjfj.5 and Sinha et al., doi:10.17632/354fsxwccb.1.
CC BY 4.0 listings. Original media rights and capture groups unresolved.
"""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path, PurePosixPath
import re
from urllib.request import Request, urlopen
from zipfile import ZipFile

from .india_mendeley import ROOT
from .plantvillage import DIRECTORY, INDEX_HASH, Window

HF = "https://huggingface.co/datasets/DigiGreen/Crop_Disease_Images"
REVISION = "2b18be861bddeb525c83cf2d7e07eb7f649dfed9"
GREEN = {
    "README.md": (6100, "a7869358657cb7a7652766368cdb737a27814c649758418f600b8aafe4449be2"),
    "annotations.csv": (365776, "dafe1504aeae926e304f1ae852692a8d4bc48a764a5d5ff4bb6d66983d766657"),
}
# Each pin addresses only the archive's central directory and end record.
INDEXES = {
    "agroguard": ("354fsxwccb", "a7009da4-ed7b-44ab-ba69-0191cdd80851", 68318675, 149515,
                  "c7386e57c2f5355535d2f0e6f0ce02425291017ca974c53996b2d45ed83034d5"),
    "tricrop-small": ("m4m6j2tjfj", "77889318-e1af-40e7-9be2-a674a4d6efde", 199396470, 1285676,
                      "31989d4cae59943af9e7fa64420cd8e0bc731eaeeb9e1e08648bfd46abdc19e1"),
    "tricrop-large": ("m4m6j2tjfj", "a011be1f-d3a6-43a9-8deb-41847c7601fc", 1816515578, 1478445,
                      "63abc23195fbdf9666bc8f0868076971f7452bf5d296cfd1cd4de97362e57bd9"),
}


def _read(url, size, expected, total=None):
    headers = {"Accept-Encoding": "identity", "User-Agent": "GuardianAI-research/1.0 (metadata only)"}
    if total:
        headers["Range"] = f"bytes={total-size}-{total-1}"
    with urlopen(Request(url, headers=headers), timeout=45) as response:
        if (not response.geturl().startswith("https://") or response.status != (206 if total else 200)
                or (total and response.headers.get("Content-Range") != f"bytes {total-size}-{total-1}/{total}")):
            raise ValueError("Unexpected metadata response")
        raw = response.read(size+1)
    if len(raw) != size or sha256(raw).hexdigest() != expected:
        raise ValueError("Changed metadata")
    return raw


def annotations(raw):
    """One vote per distinct photo record, independent of annotation order."""
    reader = csv.DictReader(StringIO(raw.decode("utf-8-sig")))
    if reader.fieldnames != ["image_file", "crop", "diagnosis", "details", "country", "state"]:
        raise ValueError("Unexpected annotation schema")
    grouped = defaultdict(list)
    for row in reader:
        if (None in row or any(v is None or (k != "details" and not v.strip()) for k,v in row.items())
                or not re.fullmatch(r"images/[0-9]{5}\.jpg", row["image_file"])):
            raise ValueError("Invalid annotation")
        labels = frozenset(part.strip() for part in row["diagnosis"].split(";"))
        if "" in labels:
            raise ValueError("Empty diagnosis")
        grouped[row["image_file"]].append((row["country"], row["state"], row["crop"], labels))
    if not grouped:
        raise ValueError("Missing annotations")
    outcomes, states = Counter(), Counter()
    multi = disagree = india = tomato = 0
    for reviews in grouped.values():
        if len({r[:2] for r in reviews}) != 1:
            raise ValueError("Contradictory registration")
        country, state, crop, labels = reviews[0]
        multi += len(reviews) > 1
        disagree += len(set(reviews)) > 1
        if country != "India":
            continue
        india += 1
        if not any(r[2] == "Tomato" for r in reviews):
            continue
        tomato += len(reviews)
        states[state] += 1
        if len(set(reviews)) > 1:
            outcomes["review_disagreement"] += 1
        elif len(labels) > 1:
            outcomes["mixed_blight" if labels & {"Early Blight", "Late Blight"} else "other_mixed"] += 1
        elif labels <= {"Early Blight", "Late Blight", "Healthy"}:
            outcomes[next(iter(labels))] += 1
        else:
            outcomes["other_single"] += 1
    return dict(annotations=sum(map(len, grouped.values())), photo_records=len(grouped),
                multiple_reviews=multi, different_crop_or_diagnosis=disagree,
                india_registration=india, tomato_reviews=tomato, tomato_records=states.total(),
                tomato_registration_states=dict(states), tomato_labels=dict(outcomes),
                verified_capture_locations=0, verified_plant_groups=0, training_authorized=False)


def historical_index():
    raw = Path("data/plantvillage/directory").read_bytes()
    if sha256(raw).hexdigest() != INDEX_HASH:
        raise ValueError("Historical index mismatch")
    with ZipFile(Window(raw, DIRECTORY)) as archive:
        return {(i.CRC, i.file_size) for i in archive.infolist()
                if i.filename.startswith("raw/color/Tomato___") and not i.is_dir()}


def contents(raw, total, historical):
    """Filename and CRC signals cannot certify photo identity, location or diagnosis."""
    groups, matches, query = Counter(), Counter(), Counter()
    keys = set()
    images = 0
    with ZipFile(Window(raw, total-len(raw))) as archive:
        for member in archive.infolist():
            path = PurePosixPath(member.filename)
            if member.is_dir() or path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
                continue
            images += 1
            folder = path.parent.name
            if "tomato" not in folder.casefold():
                continue
            groups[folder] += 1
            key = member.CRC, member.file_size
            keys.add(key)
            if key in historical:
                matches[folder] += 1
            if "google search" in folder.lower():
                query[path.parent.parent.name] += 1
    return dict(image_entries=images, tomato_entries=groups.total(), folder_entries=dict(groups),
                distinct_crc_size=len(keys), historical_crc_size_matches=dict(matches),
                search_named_entries=dict(query), verified_originals=0, training_authorized=False)


def run():
    card, table = [_read(f"{HF}/resolve/{REVISION}/{name}", *pin) for name, pin in GREEN.items()]
    if b"license: cc-by-4.0" not in card:
        raise ValueError("Recheck licence")
    report = {"digital-green": annotations(table)}
    historical = historical_index()
    for name, (key, file_id, size, length, digest) in INDEXES.items():
        url = f"{ROOT}/public-files/datasets/{key}/files/{file_id}/file_downloaded"
        report[name] = contents(_read(url, length, digest, size), size, historical)
    return report


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True))
