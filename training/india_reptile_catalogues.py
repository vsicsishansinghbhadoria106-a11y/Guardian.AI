"""Reconcile additional Indian reptile catalogues. Only API metadata, never media bytes."""
from collections import Counter
import json
import re
import time
from urllib.parse import unquote, urlencode
from urllib.request import urlopen

from .india_ibp import API, _rights
from .india_wildlife import SQUAMATA, TAXA

# Dataset key and linked Zenodo versions. Empty tuples lack a reviewed archive link.
SOURCES = {
    "f334ae5e-0991-44bb-b64b-d602f4c8c289": (),
    "d0d5ef85-71b2-4da6-b6f6-c1c3d60987d3": (),
    "6ac3f774-d9fb-4796-b3e9-92bf6c81c084": (),
    "4b286126-5658-44ac-b958-cc8fc0f511e1": (7008315,),
    "5118b71e-6eb2-45c7-a52d-a4d61a5b9dc0": (13340613,),
    "b219d9b5-ab67-46a2-85b6-278cd7e30f93": (18910401, 18923778),
    "04ec8f88-c397-44e7-8cfb-8cdf5f961ca7": (8260279,),
}


def manifest(record, number):
    """Extract only the advertised name, length and checksum for exact open releases."""
    info = record["metadata"]
    if (number not in {v for versions in SOURCES.values() for v in versions}
            or record["id"] != number or info.get("doi") != f"10.5281/zenodo.{number}"
            or info.get("license", {}).get("id") != "cc-by-4.0" or info.get("access_right") != "open"):
        raise ValueError("Archive version or terms changed")
    files = {}
    for item in record["files"]:
        name = item["key"]
        if (not name or name in files or type(item["size"]) is not int or item["size"] < 1
                or not re.fullmatch(r"md5:[a-f0-9]{32}", item["checksum"])):
            raise ValueError("Ambiguous archive file declaration")
        files[name] = item["size"], item["checksum"]
    if not files:
        raise ValueError("Empty catalogue")
    return files


def inspect_page(key, page, archives):
    """Summarize one complete search result, without retaining names or observation data."""
    if (key not in SOURCES or set(SOURCES[key]) != set(archives)
            or page.get("offset") != 0 or page.get("endOfRecords") is not True
            or not page["results"] or page.get("count") != len(page["results"])):
        raise ValueError("Incomplete catalogue or changed pagination")
    seen, files = set(), set()
    counts, labels = Counter(), Counter()
    for row in page["results"]:
        if (row.get("datasetKey") != key or row.get("countryCode") != "IN"
                or row.get("classKey") != SQUAMATA or row.get("basisOfRecord") != "HUMAN_OBSERVATION"
                or row.get("hasGeospatialIssues") or not _rights(row.get("license"))
                or type(row.get("key")) is not int or row["key"] in seen):
            raise ValueError("Unexpected or repeated occurrence")
        seen.add(row["key"])
        counts["explicit_alive"] += int(row.get("vitality") == "alive")
        counts["observer_present"] += int(bool((row.get("recordedBy") or "").strip()))
        if (row.get("species") in TAXA and row.get("taxonRank") == "SPECIES"
                and row.get("taxonomicStatus") == "ACCEPTED"
                and row.get("speciesKey") and row.get("speciesKey") == row.get("acceptedTaxonKey")):
            labels[row["species"]] += 1
        # A note can warn of a lethal event. Absence of a term cannot establish a live subject.
        note = row.get("occurrenceRemarks") or ""
        counts["possible_mortality"] += int(bool(re.search(
            r"\b(?:dead|killed|carcass|road[ -]?kill(?:ed)?|mortality|died)\b", note, re.I)))
        photos = [m for m in row.get("media", []) if m.get("type") == "StillImage"]
        if not photos:
            raise ValueError("No listed photo")
        for photo in photos:
            counts["media"] += 1
            counts["photo_licence"] += int(_rights(photo.get("license")))
            counts["photo_creator"] += int(bool((photo.get("creator") or "").strip()))
            if not archives:
                continue
            link = re.fullmatch(r"https://zenodo\.org/records?/(\d+)/files/([^/?#]+)(?:\?.*)?",
                                photo.get("identifier") or "")
            if not link or photo.get("format") != "image/jpeg":
                raise ValueError("Unreviewed catalogue link")
            release, filename = int(link[1]), unquote(link[2])
            if release not in archives or filename not in archives[release]:
                raise ValueError("Unmatched archive member")
            if (release, filename) not in files:
                files.add((release, filename))
                counts["listed_bytes"] += archives[release][filename][0]
    return dict(observations=len(seen), archive_members=len(files), evidence=counts,
                matching_species=labels, training_authorized=False, download_authorized=False)


def _read(url):
    time.sleep(1.5)
    with urlopen(url, timeout=45) as response:
        if response.geturl() != url:
            raise ValueError("Unexpected catalogue redirect")
        return json.load(response)


def census():
    for key, versions in SOURCES.items():
        params = dict(taxonKey=SQUAMATA, country="IN", hasCoordinate="true", hasGeospatialIssue="false",
                      mediaType="StillImage", limit=300, basisOfRecord="HUMAN_OBSERVATION",
                      license=["CC_BY_4_0", "CC0_1_0"], datasetKey=key)
        page = _read(API + urlencode(params, doseq=True))
        archives = {n: manifest(_read(f"https://zenodo.org/api/records/{n}"), n) for n in versions}
        yield key, inspect_page(key, page, archives)


if __name__ == "__main__":
    print(json.dumps(dict(census()), sort_keys=True))
