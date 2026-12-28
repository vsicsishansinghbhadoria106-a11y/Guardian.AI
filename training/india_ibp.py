"""Metadata-only India Biodiversity Portal review via GBIF. Never follows media links."""
from collections import Counter
import json
import time
from urllib.parse import urlencode
from urllib.request import urlopen

from .india_wildlife import ALLOWED

SOURCE = "c6b86c40-ff71-4e5e-902c-111f400d0d56"
SPECIES = ("Echis carinatus", "Bungarus caeruleus", "Lycodon aulicus", "Naja naja",
           "Daboia russelii", "Python molurus", "Varanus bengalensis", "Chamaeleo zeylanicus")
API = "https://api.gbif.org/v1/occurrence/search?"


def _rights(value):
    if not isinstance(value, str):
        return False
    return value.replace("http://", "https://").removesuffix("legalcode") in ALLOWED


def review(records):
    """Count record and media evidence separately. No identities, URLs or precise locations leave."""
    seen, taxa, summary = set(), Counter(), Counter()
    for row in records:
        key = str(row.get("key", ""))
        species = row.get("species")
        if (not key.isdecimal() or key in seen or species not in SPECIES
                or row.get("datasetKey") != SOURCE or row.get("countryCode") != "IN"
                or row.get("basisOfRecord") != "HUMAN_OBSERVATION"
                or ("hasGeospatialIssues" in row and row["hasGeospatialIssues"] is not False)
                or row.get("taxonRank") != "SPECIES" or row.get("taxonomicStatus") != "ACCEPTED"
                or not row.get("speciesKey") or row["speciesKey"] != row.get("acceptedTaxonKey")):
            raise ValueError("Unexpected or duplicate catalogue observation")
        seen.add(key)
        taxa[species] += 1
        summary["record_rights"] += int(_rights(row.get("license")))
        # The filtered search omits this flag on some records. Missing is
        # unresolved, never an affirmative geographic clearance.
        summary["explicit_geo_clear"] += int(row.get("hasGeospatialIssues") is False)
        bound = row.get("coordinateUncertaintyInMeters")
        summary["bounded_uncertainty"] += int(type(bound) in (int, float) and 0 < bound <= 5000)
        summary["recorded_state"] += int(bool((row.get("stateProvince") or "").strip()))
        summary["alive"] += int(row.get("vitality") == "alive")
        for media in row.get("media", []):
            if media.get("type") != "StillImage":
                continue
            summary["photos_listed"] += 1
            summary["photo_rights"] += int(_rights(media.get("license")))
            summary["photo_creator"] += int(bool((media.get("creator") or "").strip()))
    if not seen:
        raise ValueError("No observations to review")
    return dict(observations=len(seen), by_taxon=taxa, counts=summary,
                training_authorized=False, download_authorized=False)


def read_catalogue():
    for species in SPECIES:
        params = dict(scientificName=species, country="IN", datasetKey=SOURCE, hasCoordinate="true",
                      hasGeospatialIssue="false", mediaType="StillImage", limit=200,
                      basisOfRecord="HUMAN_OBSERVATION", license=["CC_BY_4_0", "CC0_1_0"])
        time.sleep(1.3)
        with urlopen(API+urlencode(params, doseq=True), timeout=45) as response:
            page = json.load(response)
        if (page.get("endOfRecords") is not True or page.get("count") != len(page["results"])
                or any(r.get("species") != species for r in page["results"])):
            raise ValueError("Changed coverage or taxon, recheck catalogue before reporting")
        yield from page["results"]


if __name__ == "__main__":
    print(json.dumps(review(read_catalogue()), sort_keys=True))
