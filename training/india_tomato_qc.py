"""Local aggregate QC of two CC BY 4.0 crop releases. Never assign a split or train.

K. Chettri et al., doi:10.17632/4wz7zbk635.3 (Sikkim).
S. Khan et al., doi:10.17632/rv3kxfv47y.1 (Maharashtra).
Only the published, pinned archives may enter these readers.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import PurePosixPath
from zipfile import ZipFile

from PIL import Image, ImageStat

from guardian_ml.runtime import preprocess
from .data import components, fingerprint
from .india_mendeley import CACHE, RELEASES, verify_local

SIKKIM = PurePosixPath("Sikkim Solanaceae Leaf Image Dataset/Tomato_Pepper_Field_Dataset")
FOLDERS = {"Tomato_Early_blight": 14, "Tomato_Late_blight": 17, "Tomato_healthy": 10,
           "Tomato_mosaic_virus": 22, "Tomato_Target_Spot": 9,
           "Tomato_Septoria_leaf_spot": 6, "Tomato_Bacterial_spot": 4}
SIZES = (160, 224)


def _sikkim(path):
    with ZipFile(path) as archive:
        entries = {}
        for item in archive.infolist():
            if item.is_dir():
                continue
            name = PurePosixPath(item.filename)
            if not name.is_relative_to(SIKKIM) or name.parent.name.startswith("Pepper_"):
                continue
            if (name in entries or name.parent.parent != SIKKIM or name.parent.name not in FOLDERS
                    or name.suffix.lower() not in {".jpg", ".jpeg"}
                    or not 0 < item.file_size <= 3_000_000):
                raise ValueError("Unexpected Sikkim image entry")
            entries[name] = item
        if Counter(p.parent.name for p in entries) != FOLDERS:
            raise ValueError("Incomplete Sikkim folder counts")
        for name, item in entries.items():
            yield name.parent.name, archive.read(item)


def _inspect(folder, raw):
    key = sha256(raw).hexdigest()
    row = dict(folder=folder, group=key)
    with Image.open(BytesIO(raw)) as image:
        if image.format != "JPEG":
            raise ValueError("Expected a JPEG")
        exif = image.getexif()
        row["model"] = str(exif.get(272) or "").strip()
        row["timestamp"] = bool(exif.get(306) or exif.get_ifd(34665).get(36867))
        row["elongated"] = max(image.size) >= 1.5 * min(image.size)
        if image.width * image.height > 16_000_000:
            row.update({n: "oversized" for n in SIZES})
            return row
        row["pixels"], row["dhash"] = fingerprint(BytesIO(raw))
        for n in SIZES:
            if min(image.size) < n:
                row[n] = "small"
                continue
            batch = preprocess(image, n)
            stats = ImageStat.Stat(Image.fromarray(batch[0].astype("uint8")).convert("L"))
            row[n] = ("exposure" if not 45 <= stats.mean[0] <= 220 else
                      "contrast" if stats.stddev[0] < 12 else "pass")
    return row


DAPOLI = {"Leaf miner": 65, "Alternaria": 20, "Alternaria+Leafminer": 17,
          "Insect attack": 3, "Physiological disorder": 1}


def _members(items):
    expected = {}
    for item in items:
        if item.is_directory:
            continue
        name = PurePosixPath(item.filename)
        if (not item.is_file or item.is_symlink or name in expected or name.suffix != ".jpg"
                or name.parent.parent != PurePosixPath("Real world data")
                or name.parent.name not in DAPOLI or not 0 < item.uncompressed <= 11_000_000):
            raise ValueError("Unexpected Dapoli member")
        expected[name] = item.uncompressed
    if Counter(k.parent.name for k in expected) != DAPOLI:
        raise ValueError("Incomplete Dapoli folder counts")
    return expected


def _dapoli(path):
    # One solid block. Process each member on close, without writing any files.
    import py7zr
    from py7zr.io import WriterFactory

    rows = []

    class Photo(BytesIO):
        def __init__(self, name):
            super().__init__()
            self.name = name

        def size(self):
            return self.getbuffer().nbytes

        def write(self, data):
            if self.tell() + len(data) > expected[self.name]:
                raise ValueError("Oversized image")
            return super().write(data)

        def close(self):
            if self.closed:
                return
            try:
                if self.size() != expected.pop(self.name):
                    raise ValueError("Truncated image")
                rows.append(_inspect(self.name.parent.name, self.getvalue()))
            finally:
                super().close()

    class Factory(WriterFactory):
        def create(self, filename):
            name = PurePosixPath(filename)
            if name not in expected:
                raise ValueError("Unlisted image")
            return Photo(name)

    with py7zr.SevenZipFile(path, "r", max_extract_size=520_000_000) as archive:
        expected = _members(archive.list())
        if archive.archiveinfo().blocks != 1:
            raise ValueError("Expected a single solid block")
        archive.extractall(factory=Factory())
        if expected:
            raise ValueError("Incomplete 7z extraction")
    return rows


def summarize(samples):
    return _summary([_inspect(folder, raw) for folder, raw in samples])


def _summary(rows):
    by_folder = defaultdict(list)
    for row in rows:
        by_folder[row["folder"]].append(row)
    if not rows:
        raise ValueError("Empty source")
    decoded = [r for r in rows if "pixels" in r]
    families = [family for family in components(decoded) if len(family) > 1]
    conflicts = [family for family in families if len({r["folder"] for r in family}) > 1]
    folders = {}
    for label, items in sorted(by_folder.items()):
        models = [r["model"] for r in items if r["model"]]
        folders[label] = dict(files=len(items), with_camera_model=len(models),
                              different_model_tags=len(set(models)),
                              with_timestamp=sum(r["timestamp"] for r in items),
                              aspect_at_least_1_5=sum(r["elongated"] for r in items),
                              input_checks={str(n): dict(Counter(r[n] for r in items)) for n in SIZES})
    return dict(files=len(rows), distinct_sha256=len({r["group"] for r in rows}),
                decoded=len(decoded), distinct_pixels=len({r["pixels"] for r in decoded}),
                candidate_families=len(families), candidate_files=sum(map(len, families)),
                multi_folder_families=len(conflicts), multi_folder_files=sum(map(len, conflicts)),
                folders=folders, verified_plant_groups=0, training_authorized=False)


def _load(key, root):
    spec = RELEASES[key]
    path = root/f"{key}-v{spec.version}"/spec.name
    verify_local(path, spec)
    if key == "dapoli":
        return _dapoli(path)
    return [_inspect(folder, raw) for folder, raw in _sikkim(path)]


def _cross(sources):
    """Count cross-source matches without exporting per-photo identifiers."""
    raw, pixels = set(), set()
    same_files, same_pixels, decoded = set(), set(), []
    for source, rows in sources.items():
        keys = {r["group"] for r in rows}
        exact = {r["pixels"] for r in rows if "pixels" in r}
        same_files.update(raw & keys)
        same_pixels.update(pixels & exact)
        raw.update(keys)
        pixels.update(exact)
        decoded.extend(dict(r, source=source) for r in rows if "pixels" in r)
    cross = [family for family in components(decoded) if len({r["source"] for r in family}) > 1]
    return dict(shared_sha256=len(same_files), shared_pixels=len(same_pixels),
                decoded=len(decoded), candidate_families=len(cross),
                candidate_files=sum(map(len, cross)), verified_plant_groups=0)


def audit(key, root=CACHE):
    if key != "all":
        return _summary(_load(key, root))
    sources = {name: _load(name, root) for name in RELEASES}
    return dict(sources={name: _summary(rows) for name, rows in sources.items()},
                cross_source=_cross(sources), training_authorized=False)


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", choices=[*RELEASES, "all"])
    print(json.dumps(audit(cli.parse_args().source), sort_keys=True))
