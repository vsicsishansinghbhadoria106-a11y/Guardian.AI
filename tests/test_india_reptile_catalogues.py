import json
import unittest
from unittest.mock import patch

from training.india_reptile_catalogues import SOURCES, SQUAMATA, inspect_page, manifest

SOURCE = next(k for k, versions in SOURCES.items() if 7008315 in versions)
VERSION = 7008315


def fixture():
    info = dict(doi="10.5281/zenodo.7008315", license=dict(id="cc-by-4.0"), access_right="open")
    file = dict(key="mock 1.jpg", size=39, checksum="md5:" + "3" * 32)
    record = dict(metadata=info, files=[file], id=VERSION)
    photo = dict(type="StillImage", format="image/jpeg",
                 identifier="https://zenodo.org/records/7008315/files/mock%201.jpg")
    row = dict(key=17, datasetKey=SOURCE, classKey=SQUAMATA, countryCode="IN",
               basisOfRecord="HUMAN_OBSERVATION", taxonomicStatus="ACCEPTED",
               taxonRank="SPECIES", acceptedTaxonKey=7, speciesKey=7, species="Naja naja",
               recordedBy="private observer", occurrenceRemarks="possible road kill",
               license="https://creativecommons.org/licenses/by/4.0/", media=[photo])
    return record, dict(count=1, results=[row], endOfRecords=True, offset=0)


class ReptileCatalogues(unittest.TestCase):
    def test_matching_file_does_not_make_observation_eligible(self):
        record, page = fixture()
        with patch("training.india_reptile_catalogues.urlopen") as network:
            out = inspect_page(SOURCE, page, {VERSION: manifest(record, VERSION)})
            network.assert_not_called()
        self.assertEqual(out["archive_members"], 1)
        self.assertEqual(out["matching_species"], {"Naja naja": 1})
        self.assertEqual(out["evidence"]["listed_bytes"], 39)
        self.assertEqual(out["evidence"]["possible_mortality"], 1)
        for k in ("explicit_alive", "photo_creator", "photo_licence"):
            self.assertEqual(out["evidence"][k], 0)
        for word in ("observer name", "private", "possible road", "mock", "https"):
            self.assertNotIn(word, json.dumps(out))
        self.assertFalse(out["download_authorized"] or out["training_authorized"])

    def test_licence_link_version_and_filename_pins(self):
        record, page = fixture()
        for changes in (dict(access_right="closed"), dict(license={"id": "other"}), dict(doi="other")):
            with self.assertRaises(ValueError):
                manifest(dict(record, metadata={**record["metadata"], **changes}), VERSION)
        with self.assertRaises(ValueError):
            manifest(dict(record, files=record["files"]*2), VERSION)
        photo = page["results"][0]["media"][0]
        original = photo["identifier"]
        for wrong in ("http://elsewhere.org/files/a", original.replace("7008315", "1"),
                      original.replace("mock", "other"), original.replace(".org/", ".org.example/")):
            photo["identifier"] = wrong
            with self.assertRaises(ValueError):
                inspect_page(SOURCE, page, {VERSION: manifest(record, VERSION)})

    def test_incomplete_or_wrong_occurrences(self):
        record, page = fixture()
        for changes in (dict(count=2), dict(offset=1), dict(endOfRecords=False),
                        dict(count=2, results=page["results"]*2)):
            with self.assertRaises(ValueError):
                inspect_page(SOURCE, dict(page, **changes), {VERSION: manifest(record, VERSION)})
        for change in (dict(countryCode="NZ"), dict(classKey=0), dict(datasetKey="other"),
                       dict(license=None), dict(media=[])):
            with self.assertRaises(ValueError):
                bad = dict(page, results=[dict(page["results"][0], **change)])
                inspect_page(SOURCE, bad, {VERSION: manifest(record, VERSION)})
