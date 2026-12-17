"""Small India-only research sample. Retain attribution locally without GPS or observation text."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import time
from urllib.parse import urlencode
from urllib.request import urlopen

from guardian_ml.runtime import UNKNOWN
from .data import fingerprint
from .fit import dump

SOURCE = "50c9509d-22c7-4a22-a47d-8c48425ef4a7"
ALLOWED = ("https://creativecommons.org/licenses/by/4.0/",
           "https://creativecommons.org/publicdomain/zero/1.0/")
TAXA = {"Psammophilus dorsalis": "Psammophilus dorsalis",
        "Eutropis carinata": "Eutropis carinata", "Hemidactylus frenatus": UNKNOWN,
        "Calotes versicolor": UNKNOWN, "Duttaphrynus melanostictus": UNKNOWN}


def eligible(occurrence, taxon):
    if occurrence.get("species") != taxon or occurrence.get("countryCode") != "IN":
        return
    photographer = occurrence.get("recordedBy")
    if not isinstance(photographer, str) or not photographer.strip():
        return
    for media in occurrence.get("media", []):
        rights = (media.get("license") or "").replace("http://", "https://")
        if rights not in ALLOWED:
            continue
        url = media.get("identifier") or ""
        if not re.fullmatch(r"https://inaturalist-open-data\.s3\.amazonaws\.com/photos/\d+/original\.jpg", url):
            continue
        return dict(url=url, license=rights, taxon=taxon, author=media.get("creator") or photographer,
                    gbif=str(occurrence["key"]), group=hashlib.sha256(photographer.casefold().strip().encode()).hexdigest())


def download(item):
    for attempt in range(2):
        try:
            with urlopen(item["url"].replace("original.jpg", "medium.jpg"), timeout=18) as f:
                return f.read(2_000_001)
        except OSError:
            time.sleep(attempt + 1)
    return b""


def acquire(folder, count=32):
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    credits = folder / "attribution.json"
    collected = json.loads(credits.read_text(encoding="utf8")) if credits.exists() else []
    for c in collected:
        if (not re.fullmatch(r"[0-9a-f]{64}\.jpg", c["path"]) or c["taxon"] not in TAXA
                or c["license"] not in ALLOWED):
            raise ValueError("Invalid cached photo record")
    seen = {c["group"] for c in collected}
    if len(seen) != len(collected):
        raise ValueError("Repeated observer in cache")
    for taxon in TAXA:
        label = TAXA[taxon]
        for offset in range(0, 1800, 200):
            if sum(TAXA[c["taxon"]] == label for c in collected) >= count:
                break
            query = urlencode(dict(country="IN", scientificName=taxon, mediaType="StillImage",
                limit=200, offset=offset, datasetKey=SOURCE, basisOfRecord="HUMAN_OBSERVATION"))
            time.sleep(1.1)
            with urlopen("https://api.gbif.org/v1/occurrence/search?" + query, timeout=40) as f:
                page = json.load(f)
            choices = {}
            for row in page["results"]:
                item = eligible(row, taxon)
                if item and item["group"] not in seen:
                    choices.setdefault(item["group"], item)
            needed = count - sum(TAXA[c["taxon"]] == label for c in collected)
            batch = list(choices.values())[:needed]
            # Public S3 photo bytes only. GBIF metadata requests remain rate limited.
            with ThreadPoolExecutor(max_workers=3) as pool:
                photos = list(pool.map(download, batch))
            for item, photo in zip(batch, photos):
                if not photo or len(photo) > 2_000_000:
                    continue
                item["path"] = hashlib.sha256(photo).hexdigest() + ".jpg"
                path = folder / item["path"]
                path.write_bytes(photo)
                try:
                    fingerprint(path)
                except (OSError, ValueError):
                    continue
                seen.add(item["group"])
                collected.append(item)
                dump(credits, collected)
                total = sum(TAXA[c["taxon"]] == label for c in collected)
                if total % 10 == 0:
                    print(taxon, total, flush=True)
                if total == count:
                    break
            if page["endOfRecords"]:
                break
    records = []
    for label in dict.fromkeys(TAXA.values()):
        subset = sorted([c for c in collected if TAXA[c["taxon"]] == label], key=lambda c: c["group"])
        if len(subset) < count:
            raise ValueError("Incomplete observer coverage for " + label)
        for i, c in enumerate(subset[:count]):
            if hashlib.sha256((folder / c["path"]).read_bytes()).hexdigest() != Path(c["path"]).stem:
                raise ValueError("Changed image")
            records.append(dict(path=c["path"], group=c["group"], label=label,
                                pool="test" if i % 5 == 0 else "train"))
    dump(folder / "research.json", dict(domain="reptile", group_unit="observer", dataset="GBIF " + SOURCE,
        labels=list(dict.fromkeys(TAXA.values())), records=records, size=160, license="CC BY 4.0 or CC0 per photo",
        rights_reference="attribution.json", reviewed_for_research=True))


if __name__ == "__main__":
    acquire("data/wildlife")
