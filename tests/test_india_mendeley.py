from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from training import india_mendeley as md


def listing(spec):
    terms = [{"rightsUri": "info:eu-repo/semantics/openAccess"},
             {"rightsUri": "https://creativecommons.org/licenses/by/4.0/legalcode",
              "rightsIdentifier": "cc-by-4.0"}]
    attrs = dict(doi=spec.doi, url=f"{md.ROOT}/datasets/{spec.key}/{spec.version}",
                 descriptions=[dict(descriptionType="Abstract", description=" ".join(spec.description))],
                 rightsList=terms)
    keys = ("root", *spec.folders)
    folders = [dict(id=k, parent_id=p) for k, p in zip(spec.folders, keys)]
    link = f"{md.ROOT}/public-files/datasets/{spec.key}/files/{spec.file_id}/file_downloaded"
    file = dict(filename=spec.name, id=spec.file_id, size=spec.size, status="COMPLETED",
                folder_id=keys[-1], content_details=dict(download_url=link, sha256_hash=spec.sha256,
                                                        size=spec.size))
    files = {k: [] for k in keys}
    files[keys[-1]].append(file)
    return dict(data=dict(attributes=attrs)), folders, files


class CropCatalogue(unittest.TestCase):
    def test_ledger_matches_published_pins_and_no_access_decision(self):
        data = json.loads(Path("training/india_inventory.json").read_text(encoding="utf8"))
        for name, spec in md.RELEASES.items():
            row = next(item for item in data["datasets"] if item["id"] == name)
            self.assertEqual(row["published_archive"],
                             dict(doi=spec.doi, filename=spec.name, size=spec.size,
                                  sha256=spec.sha256, payload_verified=True))
            # Files are verified, independent original capture identities are not.
            from training.india_tomato_qc import DAPOLI, FOLDERS
            measured = row["tomato_qc"]
            counts = FOLDERS if name == "sikkim" else DAPOLI
            self.assertEqual(sum(counts.values()), row["verified_tomato_files"])
            self.assertEqual(measured["files"], row["verified_tomato_files"])
            self.assertEqual({k: v["files"] for k, v in measured["folders"].items()}, counts)
            self.assertLessEqual(measured["distinct_pixels"], measured["decoded"])
            self.assertLessEqual(measured["decoded"], measured["files"])
            for values in measured["folders"].values():
                for size in ("160", "224"):
                    self.assertEqual(sum(values["input_checks"][size].values()), values["files"])
            self.assertFalse(measured["training_authorized"] or measured["verified_plant_groups"])
            self.assertEqual(row["verified_originals"], 0)
            self.assertFalse(row["allowed_roles"])

    def test_both_releases_read_metadata_only(self):
        for name, spec in md.RELEASES.items():
            record, folders, files = listing(spec)
            with TemporaryDirectory() as tmp, patch.object(
                    md, "_read", side_effect=[record, folders, *files.values()]) as get:
                result = md.review(name, Path(tmp))
                self.assertTrue(result["metadata_matched"])
                self.assertFalse(result["archive_verified"] or result["training_authorized"])
                self.assertEqual(get.call_count, 3 + len(spec.folders))
                self.assertNotIn("file_downloaded", str(get.call_args_list))
                self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_change_in_access_origin_or_description_stops_check(self):
        spec = md.RELEASES["sikkim"]
        for change in (dict(doi="other"), dict(url="https://example.invalid"), dict(rightsList=[]),
                       dict(descriptions=[])):
            record, _, _ = listing(spec)
            record["data"]["attributes"].update(change)
            with self.assertRaises(ValueError):
                md.check_record(spec, record)
        record, _, _ = listing(spec)
        record["data"]["attributes"]["rightsList"][1]["rightsIdentifier"] = "cc-by-nc"
        with self.assertRaises(ValueError):
            md.check_record(spec, record)

    def test_folder_membership_and_file_pins(self):
        spec = md.RELEASES["dapoli"]
        _, folders, files = listing(spec)
        for wrong in (folders[:1], folders * 2, [dict(r, parent_id="root") for r in folders]):
            with self.assertRaises(ValueError):
                md.check_folders(spec, wrong)
        for wrong in (dict(files, root=files[spec.folders[-1]]), {}, dict(files, extra=[])):
            with self.assertRaises(ValueError):
                md.check_files(spec, wrong)
        for change in (dict(sha256_hash="0"*64), dict(size=1),
                       dict(download_url="https://example.invalid/changed")):
            _, _, files = listing(spec)
            files[spec.folders[-1]][0]["content_details"].update(change)
            with self.assertRaises(ValueError):
                md.check_files(spec, files)

    def test_same_release_versions_cannot_be_counted_as_new_farms(self):
        spec = md.RELEASES["sikkim"]
        records = []
        for version in (1, 2, 3):
            record, folders, files = listing(replace(spec, version=version))
            records.extend([record, folders, files["root"]])
        with patch.object(md, "_read", side_effect=records) as get:
            result = md.sikkim_versions()
            self.assertEqual(get.call_count, 9)
            self.assertNotIn("file_downloaded", str(get.call_args_list))
        data = json.loads(Path("training/india_inventory.json").read_text(encoding="utf8"))
        row = next(item for item in data["datasets"] if item["id"] == "sikkim")
        for field in ("publisher_file_id", "same_archive_versions"):
            self.assertEqual(result[field], row[field])
        self.assertFalse(row["related_study"]["release_linkage_verified"])
        self.assertFalse(result["training_authorized"])
        records[5][0]["content_details"]["sha256_hash"] = "0"*64
        with patch.object(md, "_read", side_effect=records), self.assertRaisesRegex(ValueError, "digest"):
            md.sikkim_versions()

    def test_partial_or_changed_file_never_matches(self):
        original = b"synthetic"
        spec = replace(md.RELEASES["sikkim"], size=len(original), sha256=sha256(original).hexdigest())
        with TemporaryDirectory() as tmp:
            file = Path(tmp)/"mock"
            for raw in (b"partial", original[::-1]):
                file.write_bytes(raw)
                with self.assertRaises(ValueError):
                    md.verify_local(file, spec)
            file.write_bytes(original)
            md.verify_local(file, spec)
