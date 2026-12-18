"""Verified ZIP range reader for small public field cohorts. Never extract remote paths."""
from collections import Counter
import io
from pathlib import Path
import re
import struct
from zipfile import ZipFile
import zlib

from PIL import Image, ImageOps

from guardian_ml.runtime import UNKNOWN
from .fit import dump
from .plantvillage import Window
from .sources import ROOT, cached, fetch, sha

KAGGLE = "https://api.kaggle.com/v1/datasets/download/"
ARCHIVES = {
    "slif": (KAGGLE + "romiyalgeorge/slif-tomato-dataset?datasetVersionNumber=1", 6612586182, 12000000,
             "3dd3df986dbcf9eecc7307b43a749cd18eb1691db6dcde643456dd4744bc0df2"),
    "waykule": (KAGGLE + "vidyawaykule/real-image-tomato-leaf-disease-dataset?datasetVersionNumber=3",
                59820931, 1500000, "12da246d0b33b48eef68f96a826bc3d132f7144787c8db885b02282c4550f6a8"),
}
ZEN = "https://zenodo.org/records/8105154/files/"
for file, size, checksum in [
    ("tomato__part_1", 1393633291, "06df32bf3f7adeb303329d6608c7418a0bd693e1b1dda052af55862472de271f"),
    ("eggplant__part_1", 719071823, "ca3c4cabb48ae90cb47d999f548affe6d6fcd0440cc0a9fa5166111fe39eac42"),
    ("cucumber", 731075531, "242d5a8c8b7a1e5c0360ab494d6f45b602e16d9b3a2baa86998fdbcc49c3eb23"),
]:
    ARCHIVES[file] = (ZEN + file + ".zip", size, 300000, checksum)


def directory(name):
    url, size, length, checksum = ARCHIVES[name]
    path = ROOT / name / "central.idx"
    index = cached(path, url, length, checksum, (size-length, size-1, size))
    # ZIP64 locators refer to the original archive, even before the member list is read.
    # Window exposes those absolute offsets without allocating the missing archive prefix.
    with ZipFile(Window(index, size - length)) as z:
        return z.infolist()


def member(raw, offset, entry):
    if (raw[offset:offset+4] != b"PK\x03\x04" or entry.file_size > 20_000_000
            or entry.compress_size > 20_000_000 or entry.compress_type not in (0, 8)):
        raise ValueError("Invalid ZIP member")
    n, extra = struct.unpack_from("<HH", raw, offset + 26)
    begin = offset + 30 + n + extra
    payload = raw[begin:begin+entry.compress_size]
    if entry.compress_type == 8:
        payload = zlib.decompressobj(-15).decompress(payload, entry.file_size + 1)
    if len(payload) != entry.file_size or zlib.crc32(payload) != entry.CRC:
        raise ValueError("Source CRC mismatch")
    return payload


def batches(items):
    current = []
    for item in sorted(items, key=lambda x: x[0].header_offset):
        i = item[0]
        if current and (i.header_offset + i.compress_size - current[0][0].header_offset > 22_000_000
                        or i.header_offset - current[-1][0].header_offset - current[-1][0].compress_size > 200_000):
            yield current
            current = []
        current.append(item)
    if current:
        yield current


def prepare(name, items, role, complete=None):
    url, total, _, _ = ARCHIVES[name]
    root = ROOT / name
    rows = []
    exclusions = []
    for batch in batches(items):
        first, last = batch[0][0], batch[-1][0]
        start = first.header_offset
        end = min(last.header_offset + last.compress_size + 4096, total - 1)
        path = root / f"{start}-{end}.partzip"
        raw = (complete[start:end+1] if complete is not None else
               path.read_bytes() if path.exists() else fetch(url, end-start+1, (start, end, total)))
        for info, label, group, category in batch:
            data = member(raw, info.header_offset - start, info)
            target = root / (sha(data) + ".png")
            with Image.open(io.BytesIO(data)) as im:
                # Original research sources only. App inputs retain their own 16 MP cap.
                if im.width * im.height > 40_000_000 or getattr(im, "is_animated", False):
                    if role != "locked":
                        raise ValueError("Unexpected original photo dimensions")
                    exclusions.append(dict(digest=sha(data), reason="source_dimensions_or_frames"))
                    continue
                im.draft("RGB", (768, 768))
                photo = ImageOps.exif_transpose(im).convert("RGB")
                photo.thumbnail((384, 384), Image.Resampling.LANCZOS)
                photo.info.clear()
                buffer = io.BytesIO()
                photo.save(buffer, "PNG")
            pixels = buffer.getvalue()
            if target.exists():
                if target.read_bytes() != pixels:
                    raise ValueError("Cached derivative differs from verified original")
            else:
                tmp = target.with_suffix(".part")
                tmp.write_bytes(pixels)
                tmp.replace(target)
            rows.append(dict(path=target.as_posix(), group=name+":"+group, category=category, label=label,
                             source=name, split=role, sha256=sha(target.read_bytes())))
        if complete is None and not path.exists():
            tmp = path.with_suffix(".part")
            tmp.write_bytes(raw)
            tmp.replace(path)
        if complete is None or len(rows) == len(items):
            print(name, len(rows), "/", len(items), flush=True)
    dump(root / "inventory.json", rows)
    if role == "locked":
        dump(root / "excluded.json", exclusions)
        print(name, "excluded", len(exclusions), flush=True)
    return rows


def select_slif(infos):
    items = []
    for folder, label, count in [("Early_Blight", "early_blight", 42), ("Late_Blight", "late_blight", 33),
                                 ("Healthy", "healthy", 44), ("Bacterial_Spot", UNKNOWN, 12),
                                 ("Powdery_Mildew", UNKNOWN, 12)]:
        subset = [i for i in infos if re.fullmatch(rf"Raw_Dataset/{folder}/t\d+(_\d+)?\.(?i:jpe?g)", i.filename)]
        if len(subset) < count:
            raise ValueError(f"Missing originals {folder} {len(subset)}")
        if folder == "Early_Blight":
            # Spread seven six-photo blocks through the archive, avoiding a single camera burst.
            subset = [subset[block * len(subset) // 7 + j] for block in range(7) for j in range(6)]
        for info in subset[:count]:
            group = Path(info.filename).stem.split("_")[0]
            items.append((info, label, group, folder))
    return items


def train_field():
    return prepare("slif", select_slif(directory("slif")), "train")


def external():
    """Use numeric JPGs from one publisher only as a provisional external field probe."""
    url, total, _, _ = ARCHIVES["waykule"]
    root = ROOT / "waykule"
    infos = directory("waykule")
    items = []
    for folder, label in (("Early_blight", "early_blight"), ("Late_blight", "late_blight"),
                          ("Healthy", "healthy"), ("Bacterial_spot", UNKNOWN)):
        subsets = {}
        for i in infos:
            match = re.fullmatch(rf"New Real Images/{folder}/(\d+)\.jpg", i.filename)
            if match:
                number = int(match[1])
                if number % 5 == 1:
                    subsets[number] = i
        groups = sorted(subsets)
        if len(groups) < 24:
            raise ValueError("Missing field sample")
        for j in range(24):
            number = groups[j * len(groups)//24]
            items.append((subsets[number], label, f"{folder}-{number}", folder))
    # Small enough to verify and cache as one range. Never extract unrelated folders.
    path = root / "full.partzip"
    raw = cached(path, url, total, "933725643f94c837639c5aca11ab4316968bc2cf77066f8e98caefd48b49a380",
                 (0, total-1, total))
    return prepare("waykule", items, "external", complete=raw)


def independent():
    """All three archives belong to one external collection. Never enter any fitting step."""
    result = []
    for name, folders in [
            ("tomato__part_1", [("tomato__healthy", "healthy", 24), ("tomato__N", UNKNOWN, 8)]),
            ("eggplant__part_1", [("eggplant__healthy", UNKNOWN, 8)]),
            ("cucumber", [("cucumber__healthy", UNKNOWN, 8)])]:
        items = []
        infos = directory(name)
        for folder, label, count in folders:
            matches = [i for i in infos if i.filename.startswith(folder+"/") and i.filename.lower().endswith(".jpg")]
            for offset in (0, len(matches)//2):
                for item in matches[offset:offset+count//2]:
                    items.append((item, label, item.filename, folder))
        result.extend(prepare(name, items, "locked"))
    if len(result) < 24:
        raise ValueError("Insufficient eligible independent images")
    return result


if __name__ == "__main__":
    print(Counter(r["label"] for r in train_field()))
