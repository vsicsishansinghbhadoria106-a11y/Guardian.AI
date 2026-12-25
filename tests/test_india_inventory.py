import json
from pathlib import Path
import unittest

from training.india_policy import APPROVED, GROUPS, DENY


class IndiaInventory(unittest.TestCase):
    def test_inventory_never_grants_access(self):
        inventory = json.loads(Path("training/india_inventory.json").read_text(encoding="utf8"))
        records = inventory["datasets"]
        self.assertEqual(set(GROUPS), {r["domain"] for r in records})
        self.assertEqual(len(records), len({r["id"] for r in records}))
        self.assertFalse(APPROVED)
        for r in records:
            self.assertTrue(r["url"].startswith("https://"))
            self.assertFalse(r["allowed_roles"])
            self.assertTrue(r["blocker"])
            self.assertIn(r["license"], inventory["terms"])
            if DENY.search(r["url"]):
                self.assertEqual(r["decision"], "quarantined")
        self.assertEqual(sum(r["decision"] == "quarantined" for r in records), 2)
        qc = next(r for r in records if r["id"] == "gbif-qc")
        self.assertEqual(sum(qc["distribution"].values()), qc["verified_copies"])
        self.assertEqual(qc["verified_originals"], 17)
        self.assertEqual(qc["verified_copies"], qc["verified_originals"])
        self.assertEqual(qc["verified_independent_groups"], 0)
        self.assertRegex(qc["original_snapshot_sha256"], r"^[0-9a-f]{64}$")
        self.assertEqual(sum(qc["states"].values()), qc["verified_copies"])
        self.assertEqual(sum(qc["media_licenses"].values()), qc["verified_copies"])
        self.assertFalse(any(r["independent_ready"] or r["training_ready"] for r in records))


    def test_cross_release_counts(self):
        records = json.loads(Path("training/india_inventory.json").read_text(encoding="utf8"))["datasets"]
        groups = {r["id"]:r for r in records}
        crop = groups["icvdd-metadata"]
        self.assertEqual(sum(crop["verified_tomato_labels"].values()), crop["verified_tomato_rows"])
        self.assertLess(crop["verified_rows"], groups["icvdd-archive"]["reported_photos"])
        self.assertNotIn("late_blight", crop["verified_tomato_labels"])
        archive = groups["icvdd-archive"]
        self.assertEqual(archive["matched_csv_filenames"], crop["verified_rows"])
        self.assertEqual(archive["matched_csv_filenames"] + sum(archive["missing_in_csv"].values()),
                         archive["archive_entries_jpeg"])
        self.assertEqual(archive["tomato_decoded"], crop["verified_tomato_rows"])
        self.assertEqual(archive["tomato_portrait_1872x4160"] + archive["tomato_landscape_4160x1872"],
                         archive["tomato_decoded"])
        self.assertLess(archive["distinct_jpeg_sha256"], archive["archive_entries_jpeg"])
        fresh = groups["gbif-extension"]
        for field in ("media_licenses","record_licenses","distribution","states"):
            self.assertEqual(sum(fresh[field].values()), fresh["verified_originals"])
        self.assertEqual(fresh["verified_originals"]+groups["gbif-qc"]["verified_originals"],41)
        self.assertEqual(fresh["verified_independent_groups"],0)
        tomato = groups["gbif-tomato-observations"]
        self.assertEqual(tomato["verified_originals"],9)
        self.assertIsNone(tomato["distribution"])
        self.assertEqual(tomato["verified_independent_groups"],0)
        self.assertEqual(sum(tomato["states"].values()),tomato["verified_originals"])
