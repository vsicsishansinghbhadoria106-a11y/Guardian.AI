"""Provenance-only audit of a whole-site candidate reserve. No model or feature extraction.

R. U. Laskar and B. S. Meena, Assam University Silchar, CC BY 4.0,
https://doi.org/10.5281/zenodo.25384150. Do not pool with Zenodo 23969986.
"""
from collections import Counter
import csv
from datetime import date, datetime
import hashlib
from io import StringIO
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

from .plantvillage import Window
from .sources import fetch, sha

RECORD = "https://zenodo.org/api/records/25384150"
NAME = "tomato_dataset_image_sensor_series_barak_valley.zip"
SIZE = 735934737
MD5 = "3a5accb96d6002eb803eb56c72f5107c"
SHA256 = "129fed46b43870ca0b87d1a6bb3e3d568bd04f0898ffda5c7e0b6765417e28d2"
TAIL = 750000
INDEX_SHA = "52879a1776851443cf102e213f1a6bff59933f55b3752b5f533a21c34cf9476a"
CSV = "Tomato_Sensor_data_3_day_series.csv"
CSV_SHA = "88cfda8c0d6c7cbd1f7aa02242977bffe632a5c7909f2b425793cb4864c4691b"
COUNTS = {"early_blight": 213, "healthy": 459, "late_blight": 154, "leaf_miner": 303}
CODES = {str(i): label for i, label in enumerate(COUNTS)}


def verify_record(record):
    expected = RECORD + "/files/" + NAME + "/content"
    meta = record["metadata"]
    if (meta.get("access_right") != "open" or meta.get("license", {}).get("id") != "cc-by-4.0"
            or len(record["files"]) != 1):
        raise ValueError("Source rights or scope changed")
    item = record["files"][0]
    if (item["key"] != NAME or item["size"] != SIZE or item["checksum"] != "md5:" + MD5
            or item["links"]["self"] != expected):
        raise ValueError("Source archive changed")
    return expected


def inventory(raw, files, expected):
    """Validate publisher identities. Return only aggregate counts, never training rows."""
    rows = csv.reader(StringIO(raw.decode("utf-8-sig")))
    header = next(rows, [])
    if (len(header) != 86 or header[:4] != ["Image_path", "Class", "label", "PlantID"]
            or header[-1] != "Date" or len(set(header)) != len(header)):
        raise ValueError("Unexpected metadata columns")
    ids, wanted, seen = set(), {CSV}, Counter()
    days = Counter()
    for row in rows:
        if len(row) != len(header):
            raise ValueError("Unexpected metadata width")
        rel, label, code, plant = row[:4]
        path = PurePosixPath(rel)
        if (CODES.get(code) != label or not plant.strip() or plant.casefold() in ids
                or len(path.parts) != 2 or path.parent.name != label or str(path) != rel
                or path.suffix != ".jpg" or path.stem.removesuffix("_crop") != plant
                or "\\" in rel):
            raise ValueError("Inconsistent source ID, path or category")
        ids.add(plant.casefold())
        seen[label] += 1
        wanted.update(("image_root/" + rel, f"masks/{label}_masks/{path.stem}.png"))
        days[datetime.strptime(row[-1], "%d%m%Y").date()] += 1
    if seen != expected or set(files) != wanted or len(files) != len(wanted):
        raise ValueError("Missing or duplicated source files, masks or categories")
    outside = sum(n for day, n in days.items() if not date(2026, 2, 8) <= day <= date(2026, 2, 20))
    return dict(status="quarantined", counts=dict(seen), ids=len(ids), dates={
        day.isoformat(): n for day, n in sorted(days.items())}, outside_published_dates=outside)


def index_check(tail):
    if len(tail) != TAIL or sha(tail) != INDEX_SHA:
        raise ValueError("Changed directory")
    with ZipFile(Window(tail, SIZE - TAIL)) as archive:
        info = archive.infolist()
        if len(info) != 2269 or any(i.file_size > 5_000_000 for i in info):
            raise ValueError("Unexpected file inventory")
        raw = archive.read(CSV)
        if sha(raw) != CSV_SHA:
            raise ValueError("Changed metadata")
        return inventory(raw, [i.filename for i in info if not i.is_dir()], COUNTS)


def catalogue():
    url = verify_record(json.loads(fetch(RECORD, 250_000)))
    return index_check(fetch(url, TAIL, (SIZE-TAIL, SIZE-1, SIZE)))


def download(folder):
    """Resume at a verified HTTP byte offset. Never publish a partial archive."""
    url = verify_record(json.loads(fetch(RECORD, 250_000)))
    folder.mkdir(exist_ok=True, parents=True)
    target = folder / NAME
    if target.exists():
        verify_archive(target)
        return target
    partial = target.with_suffix(".zip.partial")
    with partial.open("ab") as out:
        start = out.tell()
        while start < SIZE:
            end = min(start + 16*1024**2, SIZE)
            block = fetch(url, end-start, (start, end-1, SIZE))
            if len(block) != end-start or out.tell() != start:
                raise ValueError("Interrupted transfer or concurrent write")
            out.write(block)
            out.flush()
            print("Received", end, "/", SIZE, flush=True)
            start = end
    verify_archive(partial)
    if target.exists():
        raise ValueError("Archive already present")
    partial.rename(target)
    return target


def verify_archive(path):
    if path.stat().st_size != SIZE:
        raise ValueError("Incomplete archive")
    publisher, local = hashlib.md5(), hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024*1024), b""):
            publisher.update(block)
            local.update(block)
    if publisher.hexdigest() != MD5 or local.hexdigest() != SHA256:
        raise ValueError("Zenodo file digest mismatch")
    with path.open("rb") as stream:
        stream.seek(SIZE - TAIL)
        return index_check(stream.read(TAIL))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Resume the complete 736 MB reserve")
    args = parser.parse_args()
    if args.download:
        result = verify_archive(download(Path(".local/assam-reserve")))
    else:
        result = catalogue()
    print(json.dumps(result, indent=2))
