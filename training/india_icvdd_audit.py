"""Verify ICVDD archive bytes and catalogue linkage, without extracting paths or scoring."""
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import PurePosixPath
import re
import subprocess

from PIL import Image

from .data import components, fingerprint, split_hash
from .india_icvdd import ROOT, V1, V2, CSV_SHA, catalogue, verify

ARCHIVE_SHA = "74d3832ff893ac658f12be8974e51b39e2c93788e28aaa7e979b7d88036dc851"


def members(lines):
    """Accept only bounded, regular JPEG entries in the verified two-level collection."""
    rows, names = [], set()
    for line in lines:
        fields = line.split(None, 8)
        if len(fields) != 9 or fields[0][0] not in ("d","-"):
            raise ValueError("Unsupported archive directory or member type")
        path = PurePosixPath(fields[8].replace("\\","/"))
        if (path.is_absolute() or ".." in path.parts or ":" in str(path)
                or not path.parts or path.parts[0] != "ICVDD_v1"):
            raise ValueError("Unexpected archive path")
        if fields[0][0] == "d":
            continue
        size = int(fields[4])
        key = path.name.casefold()
        if (len(path.parts) != 3 or path.suffix.lower() != ".jpg" or key in names
                or not 0 < size <= 32_000_000):
            raise ValueError("Unexpected file, repeated name or oversized image")
        names.add(key)
        rows.append((path, size))
    if not rows:
        raise ValueError("Empty directory")
    return rows


def normalize(name):
    return "_".join(name.replace("_", " ").casefold().split())


def inspect(stream, entries, labels):
    hashes, extra, mismatches = defaultdict(list), Counter(), Counter()
    seen, tomato, signatures = set(), Counter(), []
    cameras, shapes, quality = Counter(), Counter(), Counter()
    for path, size in entries:
        raw = stream.read(size)
        if len(raw) != size or raw[:2] != b"\xff\xd8":
            raise ValueError("Short or misaligned JPEG stream")
        name = path.name.casefold()
        seen.add(name)
        folder = path.parent.name
        label = labels.get(name)
        if not label:
            extra[folder] += 1
        elif normalize(folder) != normalize(label):
            mismatches[folder+" -> "+label] += 1
        sha = sha256(raw).hexdigest()
        hashes[sha].append((folder, bool(label)))
        if not folder.startswith("Tomato_"):
            continue
        tomato[label or "unmapped"] += 1
        with Image.open(BytesIO(raw)) as image:
            shapes[str(image.size)] += 1
            exif = image.getexif()
            camera = str(exif.get(272, "")).strip()
            cameras[camera if re.fullmatch(r"[A-Za-z0-9 ._+-]{1,48}", camera) else "unrecorded"] += 1
            quality["gps_tag_present"] += int(34853 in exif)
            quality["over_pixel_limit"] += int(image.width*image.height > 16_000_000)
            quality["below_min_side"] += int(min(image.size) < 224)
            if image.width*image.height > 16_000_000:
                continue
        pixels, dhash = fingerprint(BytesIO(raw))
        signatures.append(dict(group=sha, pixels=pixels, dhash=dhash, label=label))
    if stream.read(1):
        raise ValueError("Additional undeclared bytes")
    related = [c for c in components(signatures) if len(c)>1]
    duplicates = [v for v in hashes.values() if len(v)>1]
    return dict(archive_files=len(entries), matching_csv=len(set(labels)&seen),
                absent_csv_names=len(set(labels)-seen), extras=extra, discrepancies=mismatches,
                distinct_file_hashes=len(hashes), duplicate_sets=len(duplicates),
                duplicate_folders=Counter(v[0][0] for v in duplicates),
                duplicate_sets_with_catalogued_member=sum(any(y for _,y in v) for v in duplicates),
                file_inventory_sha256=split_hash(sorted(hashes)), tomato=tomato,
                dimensions=shapes, camera_models=cameras, qc=quality,
                decoded=len(signatures), distinct_pixels=len({x["pixels"] for x in signatures}),
                near_groups=len(related), related_images=sum(map(len,related)),
                conflicting_groups=sum(len({r["label"] for r in group})>1 for group in related))


def run(root=ROOT):
    path = root/V1[1]
    if verify(path,V1) != ARCHIVE_SHA or verify(root/V2[1],V2) != CSV_SHA:
        raise ValueError("Local source pin changed")
    labels, _ = catalogue((root/V2[1]).read_bytes())
    listing = subprocess.check_output(["tar","-tvf",str(path)], timeout=300)
    entries = members(listing.decode("utf8").splitlines())
    if len(entries) != 880:
        raise ValueError("Unexpected file count")
    # No tar member becomes a filesystem path. Keep one original JPEG in memory.
    with subprocess.Popen(["tar","-xOf",str(path)], stdout=subprocess.PIPE) as proc:
        try:
            result = inspect(proc.stdout, entries, labels)
        except BaseException:
            proc.kill()
            raise
        if proc.wait():
            raise ValueError("Archive decoding failed")
    return result


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True))
