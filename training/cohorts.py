"""Research-only manifests. Split by provenance before model fitting."""
from collections import Counter
from pathlib import Path
import json

import numpy as np
from PIL import Image, ImageFilter, ImageOps

from guardian_ml.runtime import UNKNOWN, digest
from .data import components, fingerprint, split_hash, tomato
from .fit import compact, dump
from .field_sources import external, independent, train_field
from .openimages import acquire, ROOT
from .plantdoc import probe

LABELS = ("early_blight", "late_blight", "healthy", UNKNOWN)
DOMAINS = ("tomato", "other_plant", UNKNOWN)
PV = Path("data/plantvillage")
DOC = Path("data/plantdoc")
PRIMARY = "5f123dc34d3c8ca7d58ca062244ad2cfadbc9f6115abe10c27453cb012b5c6d0"


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def generate_retake(rows):
    """Use distinct, unused source-test groups. Keep all derivatives in the negative test only."""
    folder = ROOT / "quality"
    folder.mkdir(exist_ok=True, parents=True)
    by_group = {r["cluster"]: r for r in rows}
    if len(by_group) < 24:
        raise ValueError("Insufficient quality test groups")
    result = []
    for i, key in enumerate(sorted(by_group)[:24]):
        src = by_group[key]
        path = folder / f"probe-{i}.png"
        if i < 12:
            kind = "blurred"
            with Image.open(PV / src["path"]) as img:
                img.convert("RGB").filter(ImageFilter.GaussianBlur(16)).save(path, "PNG")
        else:
            kind = "corrupt"
            path.write_bytes((PV / src["path"]).read_bytes()[:12] + bytes.fromhex(key[:16]))
        result.append(dict(label=UNKNOWN, domain=UNKNOWN, group=src["group"], category=kind,
                           source="retake", path=path.as_posix(), split="unrelated",
                           sha256=digest(path.read_bytes())))
    return result


def build_inventory():
    if not (PV / "splits.json").exists():
        rows, info = tomato(PV)
        dump(PV / "splits.json", rows)
        dump(PV / "audit.json", info)
    rows = read(PV / "splits.json")
    if split_hash(rows) != PRIMARY:
        raise ValueError("Changed primary dataset")
    # Use exactly the compact baseline controls. The original test is now development only.
    small = compact(rows)
    sources = []
    for r in small:
        domain = "tomato" if "Tomato___" in r["path"] else "other_plant"
        sources.append(dict(path=(PV / r["path"]).as_posix(), label=r["label"],
                            split="controlled" if r["split"] == "test" else r["split"],
                            domain=domain, category=r["label"], group=r["group"], source="pv",
                            expected=r["pixels"]))
    used = {r["cluster"] for r in small}
    sources.extend(generate_retake([r for r in rows if r["split"] == "test" and r["cluster"] not in used]))
    for r in train_field() + external():
        target = not r["category"].startswith(("cucumber__", "eggplant__"))
        sources.append(dict(r, domain="tomato" if target else "other_plant"))
    for r in acquire():
        domain = "other_plant" if r["category"] in {"ornamental", "other_crops"} else UNKNOWN
        sources.append(dict(path=(ROOT/"openimages"/r["path"]).as_posix(), source="oi",
                            label=UNKNOWN, category=r["category"], split=r["split"],
                            group=r["group"], domain=domain, sha256=r["sha256"]))
    for r in probe(DOC, rows):
        if r["label"] == "healthy":
            continue  # generic tomato leaf is not confirmed healthy
        sources.append(dict(path=(DOC/r["path"]).as_posix(), source="plantdoc", category=r["label"],
                            label=r["label"], domain="tomato", group=r["group"],
                            split="development", expected=r["pixels"]))
    return sources


def variants(path):
    # Compare reflections and quarter turns without storing image content.
    with Image.open(path) as raw:
        if raw.width * raw.height > 16_000_000 or getattr(raw, "is_animated", False):
            raise ValueError("Unsupported size")
        img = ImageOps.exif_transpose(raw).convert("L").resize((48, 48), Image.Resampling.LANCZOS)
    values = set()
    for _ in range(4):
        for view in (img, ImageOps.mirror(img)):
            small = np.asarray(view.resize((9, 8), Image.Resampling.LANCZOS))
            values.add(int.from_bytes(np.packbits(small[:, 1:] > small[:, :-1]).tobytes(), "big"))
        img = img.transpose(Image.Transpose.ROTATE_90)
    return values


def partition(items):
    """A conflicting source group or related frame invalidates the whole component."""
    expanded, retained, counts = [], [], Counter()
    for src in items:
        r = dict(src)
        path = Path(r["path"])
        if not path.resolve().is_relative_to(Path("data").resolve()) or not r["group"].strip():
            raise ValueError("Unsafe manifest entry")
        actual = digest(path.read_bytes())
        if r.get("sha256", actual) != actual:
            raise ValueError("Changed input bytes")
        r["sha256"] = actual
        if r["source"] == "retake":
            retained.append(r)
            continue
        pixels, dh = fingerprint(path)
        if r.pop("expected", pixels) != pixels:
            raise ValueError("Changed pixels")
        for variant in variants(path) | {dh}:
            expanded.append(dict(r, pixels=pixels, dhash=variant))
    for group in components(expanded):
        unique = {r["path"]: r for r in group}
        if len({(r["split"], r["domain"], r["label"]) for r in group}) > 1:
            counts["conflicting"] += len(unique)
            continue
        representative = dict(unique[min(unique)])
        representative.pop("dhash")
        retained.append(representative)
        counts["redundant"] += len(unique)-1
    retained.sort(key=lambda r: (r["source"], r["path"]))
    audit_roles(retained)
    return retained, dict(counts)


def audit_roles(rows):
    groups, files = {}, set()
    for row in rows:
        split = row["split"]
        if split not in {"train", "validation", "calibration", "controlled", "development",
                         "external", "locked", "unrelated"}:
            raise ValueError("Invalid role")
        allowed = {"pv": {"train", "validation", "calibration", "controlled"},
                   "oi": {"train", "validation", "calibration", "unrelated"}, "slif": {"train"},
                   "plantdoc": {"development"}, "waykule": {"external"}, "retake": {"unrelated"},
                   "tomato__part_1": {"locked"}, "eggplant__part_1": {"locked"}, "cucumber": {"locked"}}
        if split not in allowed.get(row["source"], set()):
            raise ValueError("Source crossed boundary")
        if row["label"] not in LABELS or row["domain"] not in DOMAINS:
            raise ValueError("Unmapped example")
        if groups.setdefault(row["group"], split) != split or row["sha256"] in files:
            raise ValueError("Related images or identical bytes across groups")
        files.add(row["sha256"])
    for split in ("train", "validation", "calibration"):
        for key, labels in [("label", LABELS), ("domain", DOMAINS)]:
            if {r[key] for r in rows if r["split"] == split} != set(labels):
                raise ValueError("Insufficient label coverage " + split)


def reserve(manifest):
    """Audit independent files only after freezing development. Never remove a training image here."""
    known = [r for path in sorted(manifest.glob("*.json")) for r in read(path)]
    if split_hash(sorted(known, key=lambda r: (r["source"], r["path"]))) != manifest.name:
        raise ValueError("Development manifests changed")
    held = [dict(r, domain="tomato" if r["source"].startswith("tomato") else "other_plant")
            for r in independent()]
    cleaned, _ = partition(known + held)
    reserved = [r for r in cleaned if r["split"] == "locked"]
    if len(reserved) < 20 or {r["label"] for r in reserved} != {UNKNOWN, "healthy"}:
        raise ValueError("Insufficient independent groups")
    target = ROOT / ("locked-" + manifest.name + ".json")
    if target.exists() and read(target) != reserved:
        raise ValueError("Reserved cohort changed")
    if not target.exists():
        dump(target, reserved)
    print("Reserved", len(reserved), split_hash(reserved))
    return reserved


def freeze():
    rows, drop = partition(build_inventory())
    folder = ROOT / "splits" / split_hash(rows)
    folder.mkdir(exist_ok=True, parents=True)
    if not all(any(r["split"] == k for r in rows) for k in
               ("unrelated", "external", "development", "controlled")):
        raise ValueError("Incomplete evaluations")
    for split in sorted(set(r["split"] for r in rows)):
        group = [r for r in rows if r["split"] == split]
        dest = folder / (split + ".json")
        if not dest.exists():
            dump(dest, group)
        if read(dest) != group:
            raise ValueError("Manifest changed")
        print(split, len(group), dict(Counter(r["label"] for r in group)))
    print("Excluded", drop, "manifest", folder)
    return folder


if __name__ == "__main__":
    freeze()
