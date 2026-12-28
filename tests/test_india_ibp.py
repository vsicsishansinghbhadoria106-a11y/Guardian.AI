from io import BytesIO
import json
import unittest
from unittest.mock import patch

from training.india_ibp import ALLOWED, SOURCE, SPECIES, read_catalogue, review


def observation():
    return dict(key=100, datasetKey=SOURCE, countryCode="IN", species=SPECIES[0],
                basisOfRecord="HUMAN_OBSERVATION", hasGeospatialIssues=False,
                taxonRank="SPECIES", taxonomicStatus="ACCEPTED", speciesKey=1, acceptedTaxonKey=1,
                recordedBy="Hidden observer", license=ALLOWED[0]+"legalcode",
                media=[dict(type="StillImage", identifier="https://example.invalid/secret.jpg")])


class IndiaPortal(unittest.TestCase):
    def test_record_rights_never_substitute_for_photo_rights(self):
        row = observation()
        stats = review([row])
        self.assertEqual(stats["counts"]["record_rights"], 1)
        self.assertEqual(stats["counts"]["photo_rights"], 0)
        self.assertEqual(stats["counts"]["photo_creator"], 0)
        self.assertNotIn("Hidden", json.dumps(stats))
        self.assertNotIn("secret", json.dumps(stats))
        del row["hasGeospatialIssues"]
        self.assertEqual(review([row])["counts"]["explicit_geo_clear"], 0)
        row["media"][0].update(license=ALLOWED[1], creator="Hidden creator")
        stats = review([row])
        self.assertEqual(stats["counts"]["photo_rights"], 1)
        self.assertFalse(stats["download_authorized"])
        self.assertFalse(stats["training_authorized"])
        self.assertNotIn("Hidden", json.dumps(stats))

    def test_no_partial_or_unrelated_results(self):
        row = observation()
        for update in (dict(countryCode="NP"), dict(speciesKey=2), dict(datasetKey="other"),
                       dict(hasGeospatialIssues=True), dict(species="other")):
            with self.assertRaises(ValueError):
                review([dict(row, **update)])
        with self.assertRaises(ValueError):
            review([row, row])
        raw = json.dumps(dict(count=201, endOfRecords=False, results=[row])).encode()
        with patch("training.india_ibp.time.sleep"), patch("training.india_ibp.urlopen",
                return_value=BytesIO(raw)) as fetch, self.assertRaisesRegex(ValueError, "coverage"):
            review(read_catalogue())
        self.assertEqual(fetch.call_count, 1)
        self.assertTrue(fetch.call_args.args[0].startswith("https://api.gbif.org/v1/occurrence/search?"))
