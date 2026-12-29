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

# Public GBIF taxonomic keys for the additional lookalike and unknown-species search.
# These are catalogue identifications for review. No species is approved for prediction.
ADDITIONAL = {
    "Lycodon fasciolatus": 11753893,
    "Craspedocephalus malabaricus": 9370234,
    "Craspedocephalus anamallensis": 11461362,
    "Hypnale hypnale": 2443917,
    "Eryx conicus": 5225641,
    "Ahaetulla farnsworthi": 10730223,
    "Sphenomorphus dussumieri": 2464301,
    "Monilesaurus rouxii": 9852860,
    "Draco dussumieri": 5226166,
    "Hemidactylus leschenaultii": 5960023,
    "Hemidactylus parvimaculatus": 5843310,
    "Cnemaspis mysoriensis": 7660527,
    "Cnemaspis palanica": 11642676,
}
EXTENDED_SEARCH = {
    "Ahaetulla borealis": 10893621,
    "Ahaetulla isabellina": 10797449,
    "Craspedocephalus macrolepis": 11910812,
    "Atretium schistosum": 8955972,
    "Calliophis nigrescens": 5227092,
    "Laudakia tuberculata": 2465514,
    "Hemidactylus reticulatus": 5959890,
    "Eutropis macularia": 2460871,
    "Hemidactylus whitakeri": 9336048,
    "Cnemaspis littoralis": 2446074,
    "Riopa punctata": 5816315,
    "Hemidactylus triedrus": 5959884,
    "Calodactylodes aureus": 2446578,
    "Salea anamallayana": 2466589,
    "Ophisops leschenaultii": 2469722,
    "Gekko gecko": 2447367,
    "Calotes grandisquamis": 2465915,
    "Cnemaspis flavigularis": 11895927,
    "Sitana spinaecephalus": 9448317,
}
ADDITIONAL.update(EXTENDED_SEARCH)
SQUAMATA = 11592253

TAXA = ("Naja naja", "Bungarus caeruleus", "Daboia russelii", "Echis carinatus",
        "Ptyas mucosa", "Lycodon aulicus", "Python molurus", "Fowlea piscator",
        "Varanus bengalensis", "Chamaeleo zeylanicus", "Bungarus fasciatus",
        "Calotes versicolor", "Dendrelaphis tristis", "Amphiesma stolatum",
        "Coelognathus helena", "Eryx johnii", "Oligodon arnensis", "Naja kaouthia",
        "Ahaetulla oxyrhyncha", "Lycodon striatus",
        "Calotes calotes", "Monilesaurus ellioti", "Psammophilus dorsalis",
        "Eutropis carinata", "Hemidactylus frenatus", "Hemidactylus flaviviridis",
        "Calotes vultuosus", "Sitana ponticeriana", "Craspedocephalus gramineus",
        "Boiga trigonata", "Lycodon capucinus", "Dendrelaphis pictus",
        "Bungarus sindanus", "Naja oxiana", "Rhabdophis plumbicolor",
        "Indotyphlops braminus", "Oligodon taeniolatus", "Ptyas korros") + tuple(ADDITIONAL)
TOMATO = "Solanum lycopersicum"
PRIOR = ("gbif-frozen-96", "wildlife", "reptiles-india")


def token(value):
    return sha256(" ".join(value.casefold().split()).encode()).hexdigest()


def screen(row, taxon):
    """Use spatial cross-checks, never infer a country from the species range."""
    if taxon in ADDITIONAL and (row.get("classKey") != SQUAMATA
                                or row.get("speciesKey") != ADDITIONAL[taxon]):
        return None
    state = row.get("stateProvince")
    admin = row.get("gadm") or {}
    nick = row.get("http://unknown.org/nick")
    record = (row.get("license") or "").replace("http://", "https://").removesuffix("legalcode")
    uncertainty = row.get("coordinateUncertaintyInMeters")
    if (taxon not in (*TAXA, TOMATO) or row.get("datasetKey") != SOURCE
            or row.get("basisOfRecord") != "HUMAN_OBSERVATION"
            or row.get("occurrenceStatus") not in ("PRESENT", "DETECTED")
            or row.get("http://unknown.org/captive_cultivated") != "wild"
            or (taxon != TOMATO and row.get("vitality") != "alive")
            or (taxon == TOMATO and row.get("vitality") not in (None, "alive"))
            or not nick or not nick.strip()
            or row.get("taxonRank") != "SPECIES" or row.get("taxonomicStatus") != "ACCEPTED"
            or not row.get("speciesKey") or row["speciesKey"] != row.get("acceptedTaxonKey")
            or row.get("hasGeospatialIssues") or record not in ALLOWED
            or admin.get("level0", {}).get("gid") != "IND"
            or not state or admin.get("level1", {}).get("name") != state
            or type(uncertainty) not in (int, float) or not 0 < uncertainty <= 5000
            or not 6 <= (row.get("decimalLatitude") or 0) <= 38
            or not 68 <= (row.get("decimalLongitude") or 0) <= 98
            or not re.fullmatch(r"\d+", str(row.get("key")))):
        return None
    item = eligible(row, taxon)
    # The historical snapshot reader deliberately knows only original.jpg.
    # GBIF also indexes original.jpeg on the very same licensed bucket.
    if not item and row.get("species") == taxon and row.get("countryCode") == "IN":
        author = row.get("recordedBy")
        if not isinstance(author, str) or not author.strip():
            return None
        for media in row.get("media", []):
            url = media.get("identifier") or ""
            rights = (media.get("license") or "").replace("http://", "https://")
            if (rights in ALLOWED and media.get("format") == "image/jpeg"
                    and re.fullmatch(r"https://inaturalist-open-data\.s3\.amazonaws\.com/photos/\d+/original\.jpeg", url)):
                item = dict(url=url, license=rights, taxon=taxon, author=media.get("creator") or author,
                            gbif=str(row["key"]), group=token(author))
                break
    if item:
        return dict(item, state=state, account=token(nick), species_key=row["speciesKey"],
                    record_license=record, uncertainty_m=uncertainty, country="IN",
                    derivative="medium"+Path(item["url"]).suffix)


def medium(item):
    if item["derivative"] == "medium.jpg":
        return download(item)
    url = item["url"]
    if not re.fullmatch(r"https://inaturalist-open-data\.s3\.amazonaws\.com/photos/\d+/original\.jpeg", url):
        raise ValueError("Unexpected media source")
    try:
        with urlopen(url.replace("original.jpeg", "medium.jpeg"), timeout=25) as f:
            return f.read(2_000_001)
    except OSError:
        return b""


def identities(item):
    return {item["gbif"], item["url"].rsplit(".", 1)[0], item["group"], token(item["author"]),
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
                or (item["taxon"] in ADDITIONAL and item.get("species_key") != ADDITIONAL[item["taxon"]])
                or item["record_license"] not in ALLOWED or item["license"] not in ALLOWED
                or item["country"] != "IN" or item["derivative"] not in ("medium.jpg", "medium.jpeg")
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


def collect(folder, target=8, pages=3, taxa=TAXA, start_page=0):
    if not taxa or len(set(taxa)) != len(taxa) or not set(taxa).issubset(TAXA):
        raise ValueError("Only reptile taxa in this snapshot")
    if (any(type(n) is not int for n in (target, pages, start_page))
            or min(target, pages) < 1 or start_page < 0 or pages + start_page > 500):
        raise ValueError("Invalid search window")
    seen, hashes = previous(Path("data"))
    for prior in sorted(folder.parent.glob("*/attribution.json")):
        verify_snapshot(prior.parent, seen, hashes)
    # Recheck the original as well as the QC rendition before admitting new copies.
    from .india_wildlife_originals import compare, fetch_original
    folder.mkdir(parents=True, exist_ok=False)
    counts, kept, stats = Counter(), [], {}
    for name in taxa:
        flow = stats[name] = Counter()
        for offset in range(start_page*200, (start_page+pages)*200, 200):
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
                    if item["gbif"] in seen or item["url"].rsplit(".", 1)[0] in seen:
                        flow["known_record_or_photo"] += 1
                    else:
                        flow["contributor_overlap"] += 1
                    continue
                photo = medium(item)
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
                try:
                    original = fetch_original(item)
                    original_sha = compare(original, item, hashes)
                    item.update(original_sha=original_sha, original_size=len(original))
                    del original
                except (ValueError, OSError):
                    flow["unverified_original"] += 1
                    continue
                (folder/(item["sha"]+".jpg")).write_bytes(photo)
                kept.append(item)
                hashes.append((pixels, dh))
                seen.update(identities(item))
                counts[name] += 1
                flow["kept"] += 1
                temp = folder/"attribution.tmp"
                temp.write_text(json.dumps(kept, sort_keys=True), encoding="utf8")
                temp.replace(folder/"attribution.json")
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
    parser.add_argument("--species", action="append", choices=TAXA)
    parser.add_argument("--pages", type=int, default=3)
    parser.add_argument("--start-page", type=int, default=0)
    parser.add_argument("--target", type=int, default=8)
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9-]{1,48}", args.run):
        parser.error("Expected a new private run identifier")
    collect(Path(".local/india-intake")/args.run, args.target, args.pages,
            args.species or TAXA, args.start_page)
