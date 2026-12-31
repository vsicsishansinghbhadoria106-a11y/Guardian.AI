"""Private QC of KhetLeaf v1.0, previously GujPlants. No model calls.

A. Chaudhari and K. Jani, Zenodo, doi:10.5281/zenodo.22937994, CC BY 4.0.
Related paper by Chaudhari, Jani and Patel, doi:10.1109/ICCCNT56998.2023.10307170.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
import json

from .india_icvdd import BASE, acquire_reviewed, verify

ROOT = Path(".local/india-catalogues/khetleaf-v1")
SPEC = (22937994, "KhetLeaf-v1.0.zip", 344180673, "6194fa758a27d3b74fd5e4f2435ba902")


def source(record, spec=SPEC):
    version, name, size, checksum = SPEC
    meta, files = record["metadata"], record["files"]
    url = BASE + str(version) + "/files/" + name + "/content"
    if (spec != SPEC or record["id"] != version or str(record["conceptrecid"]) != "22937993"
            or meta["doi"] != "10.5281/zenodo.22937994" or meta["version"] != "1.0"
            or meta["license"]["id"] != "cc-by-4.0" or meta["access_right"] != "open"
            or "Surat and Sabarkantha districts of Gujarat, India" not in meta["description"]
            or "GujPlants" not in meta["description"] or len(files) != 1
            or files[0]["key"] != name or files[0]["size"] != size
            or files[0]["checksum"] != "md5:"+checksum or files[0]["links"]["self"] != url):
        raise ValueError("KhetLeaf source, location, rights or inventory changed")
    return url


ARCHIVE_SHA = "7b05fdaecf5702bd4bada08a15d1dd12e294d58afdb24b68d9aed6ad5d6cc612"
PREFIX = "KhetLeaf-v1.0/"
PINS = {
    "README.md": "664e550e23457264e49fd4e735a77753fef01ff5b1d7872b748f7849089205ef",
    "LICENSE.txt": "cc52da5d28b1fd00ce088e184423bf99394a41a9b4185907723b4b059e8a5a74",
    "metadata/splits.csv": "d155ff3a7d93682f99c3823cc6378293492fe67e788b1bd883c8f866ec86f5af",
    "metadata/class_counts.csv": "4558e6be27c6c5d01871a798bf56a88ef10cb7259c799cd58f011a5547e060e9",
    "metadata/image_properties.csv": "0b6725b77bd0fc343ef5901a1fc4cdc221a78c26fdb66edda48d59a8eb7079c8",
}


def _metadata(archive):
    documents = {}
    for name, expected in PINS.items():
        member = archive.getinfo(PREFIX + name)
        if not 0 < member.file_size <= 500_000:
            raise ValueError("Unexpected KhetLeaf metadata size")
        raw = archive.read(member)
        if sha256(raw).hexdigest() != expected:
            raise ValueError("Changed KhetLeaf terms, counts or split")
        documents[name] = raw.decode("utf-8")
    return documents


def assignments(archive, documents):
    """Verify the whole file map. Keep only training filenames in memory for image QC."""
    import csv
    from io import StringIO

    members = archive.namelist()
    if len({key.casefold() for key in members}) != len(members):
        raise ValueError("Duplicate archive filename")
    images = {key for key in members if key.lower().endswith((".jpg", ".jpeg", ".png"))}
    counts, training, signatures = Counter(), {}, {}
    reader = csv.DictReader(StringIO(documents["metadata/splits.csv"]))
    if reader.fieldnames != ["file", "class", "split"]:
        raise ValueError("Changed membership schema")
    for row in reader:
        file, label, role = row["file"], row["class"], row["split"]
        path = PurePosixPath(file)
        key = PREFIX + file
        if (None in row or role not in ("train", "val", "test") or key not in images
                or path.parts != ("images", label, path.name) or path.as_posix() != file
                or path.suffix != ".jpg" or ".." in path.parts or "\\" in file or ":" in file):
            raise ValueError("Unexpected, missing or repeated file assignment")
        images.remove(key)
        member = archive.getinfo(key)
        if not 0 < member.file_size <= 32_000_000:
            raise ValueError("Unexpected image size")
        signature = member.CRC, member.file_size
        if signatures.setdefault(signature, role) != role:
            raise ValueError("Possible duplicate across publisher partitions")
        counts[label, role] += 1
        if role == "train":
            training[key] = label
    labels, totals = {}, Counter()
    for row in csv.DictReader(StringIO(documents["metadata/class_counts.csv"])):
        label = row["class"]
        sizes = {role:int(row["n_"+role]) for role in ("train","val","test")}
        if (label in labels or None in row or min(sizes.values()) < 1
                or sum(sizes.values()) != int(row["n_images"])):
            raise ValueError("Inconsistent source totals")
        labels[label] = sizes
        if label != "TOTAL":
            totals.update(sizes)
    if (images or totals != labels.pop("TOTAL", None) or not training
            or counts != {(label, role):n for label,d in labels.items() for role,n in d.items()}):
        raise ValueError("Publisher counts or membership disagree")
    return training, dict(splits=dict(totals), classes=labels, distinct_crc_size=len(signatures))


def review_training(archive):
    from .india_tomato_qc import summarize

    training, report = assignments(archive, _metadata(archive))
    # Open only entries explicitly assigned to the source training split.
    report["training_qc"] = summarize((label, archive.read(key)) for key, label in training.items())
    report.update(verified_independent_groups=0, training_authorized=False, model_invocations=0)
    return report


def audit(fetch=False):
    path = acquire_reviewed(SPEC, ROOT, source) if fetch else ROOT / SPEC[1]
    if path.is_symlink() or verify(path, SPEC) != ARCHIVE_SHA:
        raise ValueError("Unexpected KhetLeaf archive")
    with ZipFile(path, allowZip64=True) as archive:
        return review_training(archive)


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--fetch", action="store_true", help="Recheck source first and resume the archive if needed.")
    print(json.dumps(audit(cli.parse_args().fetch), sort_keys=True))
