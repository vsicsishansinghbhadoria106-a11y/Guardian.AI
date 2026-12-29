import json
from pathlib import Path
import unittest

from training.india_policy import APPROVED, GROUPS, DENY


class IndiaInventory(unittest.TestCase):
    def test_followup_catalogues_and_unique_qc_totals(self):
        data = json.loads(Path("training/india_inventory.json").read_text(encoding="utf8"))
        entries = {r["id"]: r for r in data["datasets"]}
        for row in entries.values():
            if isinstance(row["distribution"], dict) and row["reported_photos"] is not None:
                self.assertEqual(sum(row["distribution"].values()), row["reported_photos"])
        pools = [entries[k] for k in ("gbif-qc", "gbif-extension", "gbif-range")]
        for pool in pools:
            for key in ("distribution", "states", "media_licenses", "record_licenses"):
                self.assertEqual(sum(pool[key].values()), pool["verified_originals"])
            self.assertEqual(pool["verified_independent_groups"], 0)
        self.assertEqual(sum(r["verified_originals"] for r in pools), 49)
        self.assertEqual(sum(r["original_bytes"] for r in pools), 72314346)
        for key in ("distribution", "states"):
            self.assertEqual(len(set().union(*(r[key] for r in pools))), 16)
        flow = pools[-1]["flow"]
        self.assertEqual(flow["known_record_or_photo"] + flow["contributor_overlap"] +
                         flow["kept"], flow["metadata_pass"])
        self.assertEqual(flow["kept"], pools[-1]["verified_originals"])
        self.assertEqual(entries["code"]["acquired_before_qc"] - entries["code"]["reported_photos"], 66)
        self.assertEqual(entries["dermacon-in"]["license"], "academic-NC-SA")
        self.assertEqual(entries["dermacon-in"]["diagnoses"], 245)
        ibp = entries["ibp"]
        self.assertEqual(sum(ibp["observation_counts"].values()), 385)
        self.assertEqual(sum(ibp["record_licenses"].values()), ibp["photos_listed"])
        self.assertEqual(ibp["photo_licenses_present"], 0)
        self.assertEqual(ibp["verified_originals"], 0)
        village = entries["tomato-village-od"]
        from training.india_tomato_village import ARCHIVE_SHA
        self.assertEqual(village["license"], "NC-OD")
        self.assertEqual(village["archive_sha256"], ARCHIVE_SHA)
        self.assertEqual(village["verified_resized_entries"], sum(village["distribution"].values()))
        study = village["verified_training"]
        self.assertEqual(study["distinct_sha256"], village["distribution"]["train"])
        self.assertEqual(study["single_label"] + study["multiple_labels"] + study["unboxed"],
                         study["distinct_sha256"])
        self.assertEqual(sum(study["late_blight_only_filename_patterns"].values()),
                         study["late_blight_only"])
        self.assertLessEqual(study["late_blight_only"] + study["late_blight_with_miner"],
                             study["late_blight"])
        self.assertEqual(entries[village["parent"]]["license"], "unknown")
        self.assertEqual(village["verified_independent_groups"], 0)
        for key in ("dermacon-in", "code", "icar-ogd", "tomato-93h9p62kg4", "tomato-zfv4jj7855"):
            self.assertEqual(entries[key]["verified_originals"], 0)
            self.assertEqual(entries[key]["verified_independent_groups"], 0)

    def test_followup_reptile_catalogues_remain_closed(self):
        from training.india_reptile_catalogues import SOURCES
        from training.india_wildlife import ADDITIONAL
        records = json.loads(Path("training/india_inventory.json").read_text(encoding="utf8"))["datasets"]
        extra = [r for r in records if r.get("dataset_key") in SOURCES]
        self.assertEqual(len(extra), len(SOURCES))
        self.assertEqual(sum(r["observations"] for r in extra), 306)
        self.assertEqual(sum(r["photos_listed"] for r in extra), 317)
        self.assertEqual(sum(r["matched_archive_members"] for r in extra), 17)
        self.assertEqual(sum(r["matched_archive_bytes"] for r in extra), 34955162)
        for row in extra:
            self.assertEqual(tuple(row["archive_versions"]), SOURCES[row["dataset_key"]])
            self.assertEqual(row["verified_originals"], 0)
            self.assertEqual(row["verified_independent_groups"], 0)
        pools = [r for r in records if r["id"] in
                 {"gbif-qc", "gbif-extension", "gbif-range", "gbif-lookalikes"}]
        self.assertEqual(sum(r["verified_originals"] for r in pools), 58)
        self.assertEqual(sum(r["original_bytes"] for r in pools), 85585521)
        self.assertEqual(len(set().union(*(r["distribution"] for r in pools))), 21)
        self.assertEqual(len(set().union(*(r["states"] for r in pools))), 16)
        new = next(r for r in pools if r["id"] == "gbif-lookalikes")
        self.assertTrue(set(new["distribution"]) <= ADDITIONAL.keys())
        for key in ("states", "distribution", "media_licenses", "record_licenses"):
            self.assertEqual(sum(new[key].values()), new["verified_originals"])
        flow = new["flow"]
        self.assertEqual(flow["kept"] + flow["contributor_overlap"], flow["metadata_pass"])
        self.assertEqual(flow["kept"], new["verified_originals"])
        self.assertEqual(new["verified_independent_groups"], 0)

    def test_current_document_counts_follow_private_qc_inventory(self):
        rows = json.loads(Path("training/india_inventory.json").read_text(encoding="utf8"))["datasets"]
        wildlife = sum(r["verified_originals"] for r in rows
                       if r["domain"] == "reptile" and r["license"] == "GBIF")
        tomato = next(r["verified_originals"] for r in rows if r["id"] == "gbif-tomato-observations")
        intro = Path("INDIA_DATASET_RESEARCH.md").read_text(encoding="utf8").split("## Tomato leaves")[0]
        context = Path("PROJECT_CONTEXT.md").read_text(encoding="utf8").split("## India automation status")[-1]
        self.assertIn(f"{wildlife} reptile and {tomato} tomato observations", intro)
        self.assertIn(f"inventory records {len(rows)} sources", intro)
        self.assertIn(f"{len(rows)} review entries", context)
        self.assertIn(f"{wildlife} wildlife and {tomato} tomato observations", context)

    def test_repeated_clinical_packages_and_restricted_field_observations(self):
        data = json.loads(Path("training/india_inventory.json").read_text(encoding="utf8"))
        ledger = {item["id"]: item for item in data["datasets"]}
        code = ledger["code"]
        old = code["previous_version"]
        self.assertEqual(old["matching_packages"], 4)
        self.assertEqual(old["matching_bytes"] + old["additional_v5_bytes"], code["bytes"])
        self.assertFalse(old["patient_overlap_known"])
        self.assertEqual(code["subjects"], 704)
        field = ledger["sangali-satara"]
        self.assertEqual(field["license"], "BY-restricted")
        self.assertEqual(field["verified_originals"], 0)
        self.assertEqual(field["verified_independent_groups"], 0)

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
