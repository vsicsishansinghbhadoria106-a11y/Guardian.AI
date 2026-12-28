from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image

from training.india_oral_audit import assess
from training.india_tomato_observations import TOMATO, summary
from training.india_wildlife_originals import compare
from training.india_wildlife import SOURCE, TAXA, collect, screen, verify_snapshot, fingerprint


def observation():
    return dict(countryCode="IN", datasetKey=SOURCE, basisOfRecord="HUMAN_OBSERVATION",
                occurrenceStatus="DETECTED", vitality="alive", taxonRank="SPECIES",
                recordedBy="Test observer", speciesKey=1, acceptedTaxonKey=1, key=123,
                species=TAXA[0], taxonomicStatus="ACCEPTED", stateProvince="Goa",
                decimalLatitude=15.4, decimalLongitude=73.9, coordinateUncertaintyInMeters=50,
                gadm=dict(level0=dict(gid="IND"), level1=dict(name="Goa")),
                license="http://creativecommons.org/licenses/by/4.0/legalcode",
                media=[dict(license="https://creativecommons.org/publicdomain/zero/1.0/",
                    identifier="https://inaturalist-open-data.s3.amazonaws.com/photos/1/original.jpg")],
                **{"http://unknown.org/captive_cultivated": "wild", "http://unknown.org/nick": "test"})


class IndiaSources(unittest.TestCase):
    def test_new_reptile_search_requires_accepted_species_and_lineage(self):
        from training.india_wildlife import ADDITIONAL, SQUAMATA
        self.assertEqual(len(ADDITIONAL), len(set(ADDITIONAL.values())))
        self.assertEqual(len(TAXA), len(set(TAXA)))
        for species, key in ADDITIONAL.items():
            row = dict(observation(), species=species, speciesKey=key,
                       classKey=SQUAMATA, acceptedTaxonKey=key)
            self.assertEqual(screen(row, species)["species_key"], key)
            for change in (dict(speciesKey=1, acceptedTaxonKey=1), dict(classKey=None),
                           dict(classKey=1), dict(acceptedTaxonKey=1), dict(species=TAXA[0])):
                self.assertIsNone(screen({**row, **change}, species))

    def test_focused_search_only_checks_new_contributors(self):
        from training.india_wildlife import identities
        record = observation()
        old = screen(record, TAXA[0])
        second = dict(record, key=124, media=[dict(record["media"][0],
            identifier=record["media"][0]["identifier"].replace("/1/", "/2/"))])
        page = dict(endOfRecords=True, results=[record, second])
        with TemporaryDirectory() as tmp, patch("training.india_wildlife.previous",
                return_value=(identities(old), [])), patch("training.india_wildlife.time.sleep"), \
                patch("training.india_wildlife.urlopen", return_value=BytesIO(json.dumps(page).encode())) as fetch, \
                patch("training.india_wildlife.medium") as download:
            folder = Path(tmp)/"new"
            collect(folder, pages=1, start_page=2, taxa=[TAXA[0]])
            self.assertIn("offset=400", fetch.call_args.args[0])
            download.assert_not_called()
            flow = json.loads((folder/"flow.json").read_text())[TAXA[0]]
            self.assertEqual(flow["identity_overlap"], 2)
            self.assertEqual(flow["known_record_or_photo"], 1)
            self.assertEqual(flow["contributor_overlap"], 1)
            self.assertFalse((folder/"attribution.json").exists())

    def test_search_window_fails_before_network_or_cache(self):
        for args in (dict(start_page=-1), dict(target=0), dict(pages=501),
                     dict(taxa=[TOMATO]), dict(taxa=TAXA[:1]*2), dict(taxa=())):
            with self.assertRaises(ValueError):
                collect(None, **args)
        self.assertIsNone(screen(dict(observation(), coordinateUncertaintyInMeters=True), TAXA[0]))

    def test_dual_licenses_spatial_and_taxon_filters(self):
        row = observation()
        item = screen(row, TAXA[0])
        self.assertEqual(item["state"], "Goa")
        self.assertNotIn("decimalLatitude", item)
        for k, v in (("stateProvince", "Kerala"), ("countryCode", "NP"), ("license", None),
                     ("vitality", "dead"), ("coordinateUncertaintyInMeters", 8000),
                     ("acceptedTaxonKey", 2), ("taxonRank", "GENUS"), ("gadm", None),
                     ("hasGeospatialIssues", True), ("http://unknown.org/nick", "")):
            with self.subTest(key=k):
                self.assertIsNone(screen({**row, k:v}, TAXA[0]))
        row["media"][0]["license"] = "https://creativecommons.org/licenses/by-nc/4.0/"
        self.assertIsNone(screen(row, TAXA[0]))

    def test_long_extension_uses_same_license_and_account_checks(self):
        row = observation()
        media = row["media"][0]
        media.update(format="image/jpeg", identifier=media["identifier"].replace(".jpg", ".jpeg"))
        item = screen(row, TAXA[0])
        self.assertEqual(item["derivative"], "medium.jpeg")
        self.assertEqual(item["url"], media["identifier"])
        for k,v in (("countryCode","BR"), ("species",TAXA[1]), ("license", None)):
            self.assertIsNone(screen({**row,k:v}, TAXA[0]))
        for k,v in (("identifier", "http://example.com/original.jpeg"),
                    ("license", "unknown"), ("format", "image/png")):
            self.assertIsNone(screen(dict(row, media=[{**media,k:v}]), TAXA[0]))

    def test_species_does_not_imply_healthy_leaf(self):
        row = dict(observation(), species=TOMATO)
        del row["vitality"]
        record = screen(row, TOMATO)
        self.assertNotIn("label", record)
        record.update(original_size=500, original_sha="4"*64)
        self.assertEqual(summary([record])["condition_labels"], 0)
        self.assertIsNone(screen(dict(row, species=TAXA[1]), TAXA[1]))
        with self.assertRaises(ValueError):
            summary([dict(record, label="healthy")])
        with self.assertRaises(ValueError):
            summary([record, record])
        with self.assertRaisesRegex(ValueError, "changed original"):
            compare(b"modified", record, [])

    def test_private_snapshot_recheck(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            bio = BytesIO()
            Image.new("RGB", (48,48), (10,20,120)).save(bio, "JPEG")
            rec = screen(observation(), TAXA[0])
            pixels, dh = fingerprint(bio)
            rec.update(sha=sha256(bio.getvalue()).hexdigest(), pixels=pixels, dhash=f"{dh:016x}")
            (root/"attribution.json").write_text(json.dumps([rec]))
            path = root/(rec["sha"]+".jpg")
            path.write_bytes(bio.getvalue())
            originals = []
            self.assertEqual(compare(bio.getvalue(), rec, originals), rec["sha"])
            with self.assertRaisesRegex(ValueError, "related"):
                compare(bio.getvalue(), rec, originals)
            with self.assertRaisesRegex(ValueError, "rendition"):
                compare(bio.getvalue(), dict(rec, dhash="ffffffffffffffff"), [])
            with self.assertRaisesRegex(ValueError, "size"):
                compare(b"", rec, [])
            seen, hashes = set(), []
            self.assertEqual(verify_snapshot(root, seen, hashes)["count"], 1)
            for ids, values in ((seen, []), (set(), hashes)):
                with self.assertRaises(ValueError):
                    verify_snapshot(root, ids, values)
            path.write_bytes(b"altered")
            with self.assertRaises(ValueError):
                verify_snapshot(root, set(), [])

    def test_anatomy_linkage_and_directory_only_probe(self):
        names = []
        for n, category in enumerate(("01. Normal", "02. Variation from normal", "03. OPMD")):
            for j in range(10):
                for view in ("DT", "VT", "LB") if n == 0 else ("RB",):
                    names.append(f"SMART-OM/{category}/01. Unannotated/ABCDE{10000+n*100+j}_R_{view}.JPG")
        result = assess(names)
        self.assertEqual(result["condition_codes"], 30)
        self.assertEqual(result["shared_codes"], 10)
        self.assertNotIn("ABCDE", json.dumps(result))
        self.assertNotIn("test", result["development_views"])
        self.assertEqual(result["validation_count"], 6)
        self.assertEqual(result, assess(reversed(names)))
        with self.assertRaises(ValueError):
            assess(names+names)
