"""Indian tomato observations for collection review, never disease labels."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

from .data import fingerprint, split_hash
from .india_wildlife import SOURCE, TOMATO, screen, identities, medium
from .india_wildlife_originals import fetch_original, compare

ROOT = Path(".local/india-tomato-observations")


def summary(copies):
    seen, hashes = set(), []
    for row in copies:
        if row["taxon"] != TOMATO or row["country"] != "IN" or "label" in row or "split" in row:
            raise ValueError("Unlabelled Indian tomato observations only")
        if identities(row) & seen or row["original_sha"] in hashes:
            raise ValueError("Repeated contributor or photo")
        seen.update(identities(row))
        hashes.append(row["original_sha"])
    return dict(verified_originals=len(copies), bytes=sum(r["original_size"] for r in copies),
                verified_farms=0, condition_labels=0, states=Counter(r["state"] for r in copies),
                media=Counter(r["license"] for r in copies), record=Counter(r["record_license"] for r in copies),
                original_snapshot_sha256=split_hash(sorted(hashes)))


def acquire(folder=ROOT):
    """Keep private attribution and a medium QC rendition. Never store exact locations."""
    args = urlencode(dict(scientificName=TOMATO, country="IN", datasetKey=SOURCE,
        hasCoordinate="true", hasGeospatialIssue="false", mediaType="StillImage",
        basisOfRecord="HUMAN_OBSERVATION", limit=200))
    with urlopen("https://api.gbif.org/v1/occurrence/search?"+args+
                 "&license=CC_BY_4_0&license=CC0_1_0", timeout=60) as f:
        page = json.load(f)
    if not page["endOfRecords"]:
        raise ValueError("Coverage changed. Review pagination before sampling.")
    folder.mkdir(parents=True, exist_ok=True)
    credits = folder/"attribution.json"
    rows = json.loads(credits.read_text(encoding="utf8")) if credits.exists() else []
    summary(rows)
    seen, signatures = set(), []
    for item in rows:
        data = (folder/(item["sha"]+".jpg")).read_bytes()
        if sha256(data).hexdigest() != item["sha"]:
            raise ValueError("QC copy changed")
        seen.update(identities(item))
        signatures.append(fingerprint(BytesIO(data)))
    flow = Counter(reviewed=len(page["results"]))
    for row in sorted(page["results"], key=lambda r: r["key"]):
        item = screen(row, TOMATO)
        if not item:
            continue
        flow["metadata_pass"] += 1
        if seen & identities(item):
            flow["reused"] += 1
            continue
        try:
            data = medium(item)
            if not 0 < len(data) <= 2_000_000:
                raise ValueError("rendition")
            pixels, dh = fingerprint(BytesIO(data))
            if any(p == pixels or (h ^ dh).bit_count() <= 4 for p,h in signatures):
                flow["duplicate"] += 1
                continue
            item.update(dhash=f"{dh:016x}", pixels=pixels, sha=sha256(data).hexdigest())
            original = fetch_original(item)
            checksum = compare(original, item, signatures)
            item.update(original_sha=checksum, original_size=len(original))
            del original
        except (OSError, ValueError):
            flow["unverified"] += 1
            continue
        (folder/(item["sha"]+".jpg")).write_bytes(data)
        rows.append(item)
        seen.update(identities(item))
        temp = credits.with_suffix(".tmp")
        temp.write_text(json.dumps(rows, sort_keys=True), encoding="utf8")
        temp.replace(credits)
        print("Candidate observation", len(rows), flush=True)
    return dict(flow=flow, **summary(rows))


if __name__ == "__main__":
    print(json.dumps(acquire(), sort_keys=True))
