"""Stream public wildlife originals for integrity checks only. Do not save EXIF or photos."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import time
from urllib.request import urlopen

from PIL import Image

from .data import fingerprint, split_hash
from .india_wildlife import previous, screen, verify_snapshot

LIMIT = 20_000_000


def compare(raw, item, prior):
    if "original_sha" in item and (item.get("original_size") != len(raw)
                                    or sha256(raw).hexdigest() != item["original_sha"]):
        raise ValueError("changed original")
    if not 0 < len(raw) <= LIMIT:
        raise ValueError("size")
    with Image.open(BytesIO(raw)) as image:
        if image.format != "JPEG" or image.width*image.height > 16_000_000:
            raise ValueError("format")
        image.verify()
    pixels, dh = fingerprint(BytesIO(raw))
    if (dh ^ int(item["dhash"], 16)).bit_count() > 4:
        raise ValueError("rendition")
    if any(pixels == p or (dh ^ h).bit_count() <= 4 for p, h in prior):
        raise ValueError("related")
    prior.append((pixels, dh))
    return sha256(raw).hexdigest()


def fetch_original(item):
    key = item["gbif"]
    if not re.fullmatch(r"[0-9]+", key):
        raise ValueError("key")
    time.sleep(1.2)
    with urlopen("https://api.gbif.org/v1/occurrence/"+key, timeout=35) as f:
        current = screen(json.load(f), item["taxon"])
    if not current or any(item.get(k) != v for k, v in current.items()):
        raise ValueError("rights or observation")
    with urlopen(current["url"], timeout=45) as f:
        if f.status != 200 or f.geturl() != current["url"]:
            raise ValueError("origin")
        expected = int(f.headers.get("Content-Length", "0"))
        if not 0 < expected <= LIMIT:
            raise ValueError("length")
        raw = f.read(LIMIT+1)
        if len(raw) != expected:
            raise ValueError("truncated")
        return raw


def review(root):
    seen, hashes = previous(Path("data"))
    original_hashes = hashes.copy()
    items = []
    for path in sorted(root.glob("*/attribution.json")):
        verify_snapshot(path.parent, seen, hashes)
        items.extend(json.loads(path.read_text(encoding="utf8")))
    if not items:
        raise ValueError("Missing private QC snapshot")
    failed, species, licenses, states = Counter(), Counter(), Counter(), Counter()
    digests = []
    size = 0
    for item in items:
        try:
            raw = fetch_original(item)
            checksum = compare(raw, item, original_hashes)
        except (ValueError, OSError, Image.DecompressionBombError) as exc:
            reason = str(exc) if type(exc) is ValueError else type(exc).__name__
            failed[reason if reason in {"size", "format", "rendition", "related", "length",
                   "truncated", "changed original", "rights or observation", "origin"} else type(exc).__name__] += 1
            continue
        size += len(raw)
        species[item["taxon"]] += 1
        licenses[item["license"]] += 1
        states[item["state"]] += 1
        digests.append(checksum)
    return dict(checked=len(items), passed=len(digests), bytes=size, failed=failed,
                taxa=species, licenses=licenses, states=states, digest=split_hash(sorted(digests)))


if __name__ == "__main__":
    print(json.dumps(review(Path(".local/india-intake")), sort_keys=True))
