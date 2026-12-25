"""Offline duplicate screening for the quarantined Assam catalogue. Never produce predictions."""
import hashlib
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

import numpy as np
from PIL import Image, ImageOps

from .assam_reserve import NAME, verify_archive
from .cohorts import PRIMARY, read, split_hash
from .data import components, fingerprint
from .field_protocol import validate
from .sources import sha

MAX_PIXELS = 16_000_000


def development(manifest):
    """Load identities for the full retained PV split, original PlantDoc and field development."""
    validate(manifest)
    prior = read(Path("data/plantvillage/splits.json"))
    if split_hash(prior) != PRIMARY:
        raise ValueError("Changed PlantVillage membership")
    pairs = [(r["pixels"], r["dhash"]) for r in prior]
    files = list(Path("data/plantdoc").glob("*.img"))
    if len(files) != 48:
        raise ValueError("Need all prior PlantDoc photos")
    for path in files:
        raw = path.read_bytes()
        if hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest() != path.stem:
            raise ValueError("Changed PlantDoc image")
        pairs.append(fingerprint(path))
    for role in ("train","validation","calibration","controlled","development","external","unrelated"):
        for row in read(manifest/(role+".json")):
            if row["split"] != role:
                raise ValueError("Wrong role")
            if row["source"] in {"plantdoc","pv"}:
                continue
            path = Path(row["path"])
            if sha(path.read_bytes()) != row["sha256"]:
                raise ValueError("Changed development example")
            if row["source"] == "retake" and row["category"] == "corrupt":
                continue
            pairs.append(fingerprint(path))
    if split_hash(sorted(pairs)) != "2d16d7ec8556c884d61775203a615b275fe99bd34ffda3b2b6f19a143582af30":
        raise ValueError("Changed development fingerprint inventory")
    return pairs


def fingerprints(rgb):
    """Use the same decoded-pixel and difference hashes as the development inventory.

    Downsample in two orientations first to bound RAM for large field photographs.
    """
    hasher = hashlib.sha256(str(rgb.size).encode())
    for y in range(0, rgb.height, 256):
        hasher.update(rgb.crop((0, y, rgb.width, min(y+256, rgb.height))).tobytes())
    gray = rgb.convert("L")
    hashes = set()
    for thumb in (gray.resize((9,8), Image.Resampling.LANCZOS),
                  gray.resize((8,9), Image.Resampling.LANCZOS).transpose(Image.Transpose.ROTATE_90)):
        for _ in range(2):
            for image in (thumb, ImageOps.mirror(thumb)):
                a = np.asarray(image)
                hashes.add(int.from_bytes(np.packbits(a[:,1:] > a[:,:-1]).tobytes(), "big"))
            thumb = thumb.transpose(Image.Transpose.ROTATE_180)
    return hasher.hexdigest(), hashes


def inspect_photo(jpeg, mask):
    """No resizing to bypass limits. Reject or count uncheckable inputs separately."""
    with Image.open(BytesIO(jpeg)) as src, Image.open(BytesIO(mask)) as outline:
        if src.format != "JPEG" or outline.format != "PNG" or src.size != outline.size:
            raise ValueError("Mismatched mask or image format")
        if src.width*src.height > MAX_PIXELS or getattr(outline, "is_animated", False):
            return None
        outline.verify()
        return fingerprints(ImageOps.exif_transpose(src).convert("RGB"))


def compare(prior, incoming):
    """Only return aggregate warnings. A candidate match needs separate human review."""
    rows = [dict(group=f"old-{i}", pixels=pixel, dhash=dh, old=True)
            for i,(pixel,dh) in enumerate(prior)]
    exact = {p for p,_ in prior}
    observed = set()
    repeated = shared = 0
    for i, (pixel, hashes) in enumerate(incoming):
        shared += pixel in exact
        repeated += pixel in observed
        observed.add(pixel)
        rows.extend(dict(group=f"new-{i}", pixels=pixel, dhash=dh, old=False) for dh in hashes)
    overlaps, related = set(), set()
    for family in components(rows):
        new = {r["group"] for r in family if not r["old"]}
        if any(r["old"] for r in family):
            overlaps.update(new)
        if len(new)>1:
            related.update(new)
    return dict(prior=len(prior), checked=len(incoming), exact_prior_matches=shared,
                repeated_new_pixels=repeated, possible_prior_overlap=len(overlaps),
                possible_internal_relatives=len(related))


def run(path, manifest):
    report = verify_archive(path)
    prior = development(manifest)
    checked, skipped = [], 0
    with ZipFile(path) as archive:
        for name in sorted(archive.namelist()):
            if not name.endswith(".jpg"):
                continue
            item = PurePosixPath(name)
            mask = f"masks/{item.parent.name}_masks/{item.stem}.png"
            pair = inspect_photo(archive.read(name), archive.read(mask))
            if pair is None:
                skipped += 1
            else:
                checked.append(pair)
            if (len(checked)+skipped) % 200 == 0:
                print("Screened",len(checked)+skipped,flush=True)
    if len(checked)+skipped != report["ids"]:
        raise ValueError("Incomplete photo inventory")
    return dict(status="quarantined", uncheckable=skipped, **compare(prior,checked))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    print(json.dumps(run(Path(".local/assam-reserve")/NAME, parser.parse_args().manifest), indent=2))
