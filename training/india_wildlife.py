"""Public research-grade India observations. Private attribution, medium QC copies only."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import time
from urllib.parse import urlencode
from urllib.request import urlopen

from .data import fingerprint
from .wildlife import SOURCE, ALLOWED, eligible, download

TAXA = ("Naja naja", "Bungarus caeruleus", "Daboia russelii", "Echis carinatus",
        "Ptyas mucosa", "Lycodon aulicus", "Python molurus", "Fowlea piscator",
        "Varanus bengalensis", "Chamaeleo zeylanicus", "Bungarus fasciatus",
        "Calotes versicolor")
PRIOR = ("gbif-frozen-96", "wildlife", "reptiles-india")


def token(value):
    return sha256(" ".join(value.casefold().split()).encode()).hexdigest()


def screen(row, taxon):
    """Use spatial cross-checks, never infer a country from the species range."""
    state = row.get("stateProvince")
    admin = row.get("gadm") or {}
    nick = row.get("http://unknown.org/nick")
    record = (row.get("license") or "").replace("http://", "https://").removesuffix("legalcode")
    uncertainty = row.get("coordinateUncertaintyInMeters")
    if (taxon not in TAXA or row.get("datasetKey") != SOURCE
            or row.get("basisOfRecord") != "HUMAN_OBSERVATION"
            or row.get("occurrenceStatus") not in ("PRESENT", "DETECTED")
            or row.get("http://unknown.org/captive_cultivated") != "wild"
            or row.get("vitality") != "alive" or not nick or not nick.strip()
            or row.get("taxonRank") != "SPECIES" or row.get("taxonomicStatus") != "ACCEPTED"
            or not row.get("speciesKey") or row["speciesKey"] != row.get("acceptedTaxonKey")
            or row.get("hasGeospatialIssues") or record not in ALLOWED
            or admin.get("level0", {}).get("gid") != "IND"
            or not state or admin.get("level1", {}).get("name") != state
            or not isinstance(uncertainty, (int, float)) or not 0 < uncertainty <= 5000
            or not 6 <= (row.get("decimalLatitude") or 0) <= 38
            or not 68 <= (row.get("decimalLongitude") or 0) <= 98
            or not re.fullmatch(r"\d+", str(row.get("key")))):
        return None
    item = eligible(row, taxon)
    if item:
        return dict(item, state=state, account=token(nick), species_key=row["speciesKey"],
                    record_license=record, uncertainty_m=uncertainty, country="IN",
                    derivative="medium.jpg")


def identities(item):
    return {item["gbif"], item["url"], item["group"], token(item["author"]),
            item.get("account", item["group"])}


def previous(root):
    seen, hashes = set(), []
    for name in PRIOR:
        folder = root/name
        records = json.loads((folder/"attribution.json").read_text(encoding="utf8"))
        if len(records) != (128 if name == "reptiles-india" else 96):
            raise ValueError("Incomplete earlier wildlife pool")
        for rec in records:
            seen.update(identities(rec))
            photo = folder/rec.get("path", rec["gbif"]+".jpg")
            if sha256(photo.read_bytes()).hexdigest() != rec.get("sha", photo.stem):
                raise ValueError("Earlier wildlife file changed")
            hashes.append(fingerprint(photo))
    return seen, hashes


def verify_snapshot(folder, seen, hashes):
    records = json.loads((folder/"attribution.json").read_text(encoding="utf8"))
    totals, states, rights = Counter(), Counter(), Counter()
    size = 0
    for item in records:
        sha = item["sha"]
        if (not re.fullmatch("[0-9a-f]{64}", sha) or item["taxon"] not in TAXA
                or item["record_license"] not in ALLOWED or item["license"] not in ALLOWED
                or item["country"] != "IN" or item["derivative"] != "medium.jpg"
                or identities(item) & seen):
            raise ValueError("Invalid wildlife snapshot or reused contributor")
        photo = (folder/(sha+".jpg")).read_bytes()
        if sha256(photo).hexdigest() != sha:
            raise ValueError("Changed wildlife bytes")
        pixels, dh = fingerprint(BytesIO(photo))
        if (pixels != item["pixels"]
                or f"{dh:016x}" != item["dhash"]
                or any(p == pixels or (h ^ dh).bit_count() <= 4 for p, h in hashes)):
            raise ValueError("Changed or repeated wildlife image")
        seen.update(identities(item))
        hashes.append((pixels, dh))
        size += len(photo)
        totals[item["taxon"]] += 1
        states[item["state"]] += 1
        rights[item["license"]] += 1
    return dict(count=len(records), bytes=size, species=totals, states=states, licenses=rights)


def collect(folder, target=8, pages=3):
    seen, hashes = previous(Path("data"))
    for prior in sorted(folder.parent.glob("*/attribution.json")):
        verify_snapshot(prior.parent, seen, hashes)
    folder.mkdir(parents=True, exist_ok=False)
    counts, kept, stats = Counter(), [], {}
    for name in TAXA:
        flow = stats[name] = Counter()
        for offset in range(0, pages*200, 200):
            query = urlencode(dict(scientificName=name, country="IN", hasCoordinate="true",
                hasGeospatialIssue="false", datasetKey=SOURCE, mediaType="StillImage",
                limit=200, offset=offset, basisOfRecord="HUMAN_OBSERVATION"))
            time.sleep(1.2)
            try:
                with urlopen("https://api.gbif.org/v1/occurrence/search?"+query+
                             "&license=CC_BY_4_0&license=CC0_1_0", timeout=45) as f:
                    page = json.load(f)
            except (OSError, ValueError):
                flow["query_errors"] += 1
                break
            for row in page["results"]:
                flow["reviewed"] += 1
                item = screen(row, name)
                if item is None:
                    continue
                flow["metadata_pass"] += 1
                if seen & identities(item):
                    flow["identity_overlap"] += 1
                    continue
                photo = download(item)
                if not photo or len(photo) > 2_000_000:
                    flow["unavailable"] += 1
                    continue
                try:
                    pixels, dh = fingerprint(BytesIO(photo))
                except (OSError, ValueError):
                    flow["bad_image"] += 1
                    continue
                if any(p == pixels or (h ^ dh).bit_count() <= 4 for p, h in hashes):
                    flow["duplicate"] += 1
                    continue
                item.update(sha=sha256(photo).hexdigest(), pixels=pixels, dhash=f"{dh:016x}")
                (folder/(item["sha"]+".jpg")).write_bytes(photo)
                kept.append(item)
                hashes.append((pixels, dh))
                seen.update(identities(item))
                counts[name] += 1
                flow["kept"] += 1
                (folder/"attribution.json").write_text(json.dumps(kept, sort_keys=True), encoding="utf8")
                if counts[name] >= target:
                    break
            if counts[name] >= target or page["endOfRecords"]:
                break
        print(name, dict(flow), flush=True)
        (folder/"flow.json").write_text(json.dumps(stats, sort_keys=True), encoding="utf8")
    print("Candidate copies only", len(kept), "No independent or training assignment")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9-]{1,48}", args.run):
        parser.error("Expected a new private run identifier")
    collect(Path(".local/india-intake")/args.run)
