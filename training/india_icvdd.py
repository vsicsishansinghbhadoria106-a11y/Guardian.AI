"""Audit open ICVDD-5 records without assigning any training or evaluation roles."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import md5, sha256
from http.client import IncompleteRead
from io import StringIO
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import time
from urllib.request import Request, urlopen

ROOT = Path(".local/india-catalogues/icvdd")
BASE = "https://zenodo.org/api/records/"
V1 = (16887544, "ICVDD_v1.rar", 1831054268, "c15b6c9a03b16255b7e12ebf6b205bc6")
V2 = (23108603, "metadata.csv", 171994, "46c160146535a9c97a3b84b349841c5b")
CSV_SHA = "e57dc2b90bb0b48851b0b66d96bf6aec8adf48216d85fb9226518fff0545979b"


def source(record, spec):
    version, name, size, checksum = spec
    meta = record["metadata"]
    files = record["files"]
    url = BASE+str(version)+"/files/"+name+"/content"
    if (record["id"] != version or str(record.get("conceptrecid")) != "16887543"
            or meta["doi"] != f"10.5281/zenodo.{version}" or meta["access_right"] != "open"
            or meta["license"]["id"] != "cc-by-4.0" or len(files) != 1 or files[0]["key"] != name
            or files[0]["size"] != size or files[0]["checksum"] != "md5:"+checksum
            or files[0]["links"]["self"] != url):
        raise ValueError("Changed ICVDD source, rights or file declaration")
    return url


def verify(path, spec):
    legacy, strong = md5(usedforsecurity=False), sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024**2), b""):
            strong.update(chunk)
            legacy.update(chunk)
    if path.stat().st_size != spec[2] or legacy.hexdigest() != spec[3]:
        raise ValueError("Publisher checksum mismatch for "+spec[1])
    return strong.hexdigest()


def acquire(spec, root=ROOT):
    return acquire_reviewed(spec, root, source)


def acquire_reviewed(spec, root, check_record):
    """Resume an explicitly reviewed, dataset-specific Zenodo source in private storage."""
    version, name, size, _ = spec
    with urlopen(BASE+str(version), timeout=45) as f:
        url = check_record(json.load(f), spec)
    if url != BASE+str(version)+"/files/"+name+"/content" or Path(name).name != name:
        raise ValueError("Unexpected Zenodo content path")
    root.mkdir(exist_ok=True, parents=True)
    final = root/name
    tmp = root/(name+".partial")
    if not final.exists():
        offset = tmp.stat().st_size if tmp.exists() else 0
        if shutil.disk_usage(root).free < size-offset+2_000_000_000:
            raise ValueError("Insufficient working space")
        while offset < size:
            end = min(offset+16*1024**2, size)
            for attempt in range(3):
                try:
                    req = Request(url, headers={"Range": f"bytes={offset}-{end-1}"})
                    with urlopen(req, timeout=100) as f:
                        if (f.status != 206 or
                                f.headers.get("Content-Range") != f"bytes {offset}-{end-1}/{size}"):
                            raise ValueError("Unexpected response range")
                        raw = f.read(end-offset+1)
                    if len(raw) != end-offset:
                        raise OSError("Incomplete download")
                    break
                except (OSError, IncompleteRead) as exc:
                    # A truncated HTTP chunk has no verified range. Retry
                    # from the unchanged file boundary and discard partial bytes.
                    if getattr(exc, "code", 0) in (401,403,404,429) or attempt == 2:
                        raise
                    time.sleep(3**attempt)
            with tmp.open("ab") as out:
                if out.tell() != offset:
                    raise ValueError("Concurrent archive writer")
                out.write(raw)
            offset = end
            print(name, offset, "/", size, flush=True)
        strong = verify(tmp, spec)
        tmp.rename(final)
    else:
        strong = verify(final, spec)
    print("Verified", name, strong, flush=True)
    return final


def catalogue(raw):
    reader = csv.DictReader(StringIO(raw.decode("utf-8-sig")))
    if reader.fieldnames != ["image_path", "text", "label", "label_id"]:
        raise ValueError("Unexpected ICVDD schema")
    labels, ids, by_file, captions = {}, {}, {}, defaultdict(set)
    days, counts = Counter(), Counter()
    for row in reader:
        name = PurePosixPath(row["image_path"]).name
        label, ident = row["label"], row["label_id"]
        if (name.casefold() in by_file or not name or not row["text"].strip() or not label
                or not ident.isdigit() or labels.setdefault(ident, label) != label
                or ids.setdefault(label, ident) != ident):
            raise ValueError("Duplicate filename, invalid label or missing metadata")
        by_file[name.casefold()] = label
        if label.startswith("Tomato_"):
            match = re.fullmatch(r"IMG(\d{8})\d{6}\.jpg", name)
            days[match[1] if match else "unparsed"] += 1
            counts[label] += 1
            captions[row["text"].strip()].add(label)
    if not counts:
        raise ValueError("No tomato records")
    return by_file, dict(rows=len(by_file), classes=len(labels), tomato=counts,
                         filename_days=days, unique_tomato_captions=len(captions),
                         captions_with_conflicts=sum(len(v)>1 for v in captions.values()))


def temporal_probe(by_file, gaps=(5, 10, 30, 60, 300)):
    """Sensitivity analysis only. Filename times do not identify plants or sites."""
    series = sorted((datetime.strptime(name.casefold(), "img%Y%m%d%H%M%S.jpg"), label)
                    for name,label in by_file.items() if label.startswith("Tomato_"))
    if not series:
        raise ValueError("Empty tomato subset")
    report = {}
    for seconds in gaps:
        blocks = []
        for stamp, label in series:
            if not blocks or (stamp-blocks[-1][-1][0]).total_seconds() > seconds:
                blocks.append([])
            blocks[-1].append((stamp,label))
        report[str(seconds)] = dict(blocks=len(blocks), largest=max(map(len,blocks)),
            mixed_labels=sum(len({label for _,label in block})>1 for block in blocks))
    return report


def reconcile(names, by_file):
    # An exact basename match is evidence of a shared name, never proof of plant identity.
    listing = Counter()
    for entry in names:
        path = PurePosixPath(entry.replace("\\", "/"))
        if path.is_absolute() or ".." in path.parts or ":" in entry:
            raise ValueError("Unsafe archive member")
        if path.suffix.casefold() in (".jpg", ".jpeg", ".png", ".webp"):
            listing[path.name.casefold()] += 1
    return dict(images=sum(listing.values()), matched=sum(listing[f]==1 for f in by_file),
                unmatched=sum(listing[f]==0 for f in by_file),
                repeated_names=sum(n>1 for n in listing.values()),
                tomato_unique_matches=Counter(label for f,label in by_file.items()
                    if label.startswith("Tomato_") and listing[f]==1))


def audit_catalogue(archive=False):
    raw = acquire(V2).read_bytes()
    if sha256(raw).hexdigest() != CSV_SHA:
        raise ValueError("Unrecognized catalogue")
    files, report = catalogue(raw)
    report["temporal_probe"] = temporal_probe(files)
    if archive:
        import subprocess
        path = acquire(V1)
        # Only list the verified archive. Never extract paths supplied by an archive.
        result = subprocess.run(["tar", "-tf", str(path)], capture_output=True, timeout=360)
        if result.returncode:
            raise ValueError("RAR directory read failed, no data admitted")
        report["archive"] = reconcile(result.stdout.decode("utf8").splitlines(), files)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", action="store_true")
    audit_catalogue(parser.parse_args().archive)
