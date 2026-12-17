"""SMART-OM v1. A public research experiment on camera framing only."""
from collections import defaultdict
import hashlib
from pathlib import PurePosixPath
import re
import time
from urllib.request import Request, urlopen
import zipfile

from guardian_ml.runtime import UNKNOWN
from .clinical_bench import research_run, write_rgb, UnsupportedPhoto
from .fit import Experiment

URL = "https://ndownloader.figshare.com/files/61924579"
SIZE = 1_005_947_172
INDEX = SIZE - 1_500_000
INDEX_SHA256 = "4e31ee1ac876445b2b98e2ecc69801234dbe754813d09c89301dd5a540062ef5"
PREFIX = "SMART-OM/01. Normal/01. Unannotated/"
PATTERN = re.compile(r"([A-Za-z]{5}\d{5,6})_([RW])_(DT|VT|LB|RB|UL|LL|UA|LA)\.(?i:jpe?g|png)")
VIEWS = ("dorsal_tongue", "ventral_tongue", UNKNOWN)


def fetch(start, end):
    for attempt in range(4):
        try:
            request = Request(URL, headers={"Range": f"bytes={start}-{end-1}"})
            with urlopen(request, timeout=90) as f:
                if f.headers.get("Content-Range") != f"bytes {start}-{end-1}/{SIZE}":
                    raise ValueError("Incorrect archive range")
                data = f.read(end - start + 1)
                if len(data) != end - start:
                    raise OSError("Short archive response")
            return data
        except OSError:
            if attempt == 3:
                raise RuntimeError("Public archive unavailable") from None
            time.sleep(2 ** attempt)


def select_views(names):
    # Exclude ambiguous filenames, different annotation variants and cross-site IDs.
    people = defaultdict(list)
    for name in sorted(names):
        if not name.startswith(PREFIX):
            continue
        match = PATTERN.fullmatch(PurePosixPath(name).name)
        if match:
            person, site, code = match.groups()
            label = {"DT": VIEWS[0], "VT": VIEWS[1]}.get(code, UNKNOWN)
            people[person.upper()].append((site, label, name))
    def key(person):
        return hashlib.sha256(("2026:" + person).encode()).digest()
    choices = {}
    for person in sorted(people, key=key):
        options = people[person]
        if len({x[0] for x in options}) != 1:
            continue
        # One image per participant. Require all three choices to avoid class-selection bias.
        by_view = {label: [t for t in options if t[1] == label] for label in VIEWS}
        if not all(by_view.values()):
            continue
        order = int.from_bytes(key(person), "big")
        images = by_view[VIEWS[order % 3]]
        site, label, name = images[(order // 3) % len(images)]
        choices[name] = (label, "test" if site == "W" else "train")
    return choices


def oral(root):
    """Read only the raw normal image range plus the pinned central directory. No metadata tables."""
    archive = root / "public.zip"
    index = fetch(INDEX, SIZE)
    if hashlib.sha256(index).hexdigest() != INDEX_SHA256:
        raise ValueError("Changed public index")
    with archive.open("wb") as stream:
        stream.seek(INDEX)
        stream.write(index)
    with zipfile.ZipFile(archive) as z:
        choices = select_views(z.namelist())
        infos = sorted((z.getinfo(n) for n in choices), key=lambda item: item.header_offset)
    print("Eligible single-view participants", len(infos), flush=True)
    if not infos or any(item.file_size > 8_000_000 or item.header_offset >= 458_000_000 for item in infos):
        raise ValueError("Changed normal-view layout")
    # Fill only blocks that contain selected source files. ZIP CRCs come from the pinned index.
    block = 16 * 1024**2
    end = 458_000_000
    with archive.open("r+b") as stream:
        for offset in range(0, end, block):
            stop = min(end, offset + block)
            if any(i.header_offset < stop and i.header_offset + i.compress_size + 4096 > offset for i in infos):
                stream.seek(offset)
                stream.write(fetch(offset, stop))
    items = []
    with zipfile.ZipFile(archive) as z:
        for i, item in enumerate(infos):
            label, pool = choices[item.filename]
            try:
                path = write_rgb(root, i, z.read(item.filename), size=160)
            except UnsupportedPhoto:
                continue
            items.append(dict(path=path, group=f"subject-{i}", label=label, pool=pool))
    print("Outside input limits", len(infos) - len(items), flush=True)
    cfg = Experiment("oral", "SMART-OM 10.6084/m9.figshare.31341790.v1 (views only)",
                     "CC BY 4.0", VIEWS, batch=8)
    return cfg, items


if __name__ == "__main__":
    research_run(oral)
