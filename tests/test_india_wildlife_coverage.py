from hashlib import sha256
import json
import unittest

from training.india_wildlife_coverage import ALLOWED, check_batch, coverage, split_hash


def private_record():
    return dict(state="private region", taxon="Naja naja", author="private credit",
                sha=sha256(b"fixture").hexdigest(), license=ALLOWED[0], record_license=ALLOWED[1],
                original_sha=sha256(b"original").hexdigest(), original_size=8)


def expected(row):
    return dict(id="gbif-additional", domain="reptile", country="IN", license="GBIF",
                allowed_roles=[], training_ready=False, independent_ready=False,
                verified_independent_groups=0, verified_copies=1, verified_originals=1,
                bytes=7, original_bytes=8, distribution={row["taxon"]: 1}, states={row["state"]: 1},
                media_licenses={"CC-BY-4.0": 1}, record_licenses={"CC0-1.0": 1},
                medium_snapshot_sha256=split_hash([row["sha"]]),
                original_snapshot_sha256=split_hash([row["original_sha"]]))


class Coverage(unittest.TestCase):
    def test_changed_or_recycled_private_receipts_fail(self):
        record = private_record()
        entry = expected(record)
        for patch in (dict(original_size=7), dict(original_sha="a"*64), dict(sha="b"*64),
                      dict(state="other"), dict(license=ALLOWED[1]), dict(taxon="Lycodon aulicus")):
            with self.assertRaises(ValueError):
                check_batch(entry, [dict(record, **patch)], 7, set())
        for patch in (dict(verified_independent_groups=1), dict(allowed_roles=["train"]),
                      dict(bytes=6), dict(country="US"), dict(verified_copies=2)):
            with self.assertRaises(ValueError):
                check_batch(dict(entry, **patch), [record], 7, set())
        seen = set()
        self.assertEqual(check_batch(entry, [record], 7, seen), 1)
        with self.assertRaisesRegex(ValueError, "repeated"):
            check_batch(entry, [record], 7, seen)

    def test_legacy_qc_cannot_count_as_reverified_originals(self):
        record = private_record()
        entry = dict(expected(record), id="gbif-qc")
        with self.assertRaises(ValueError):
            check_batch(entry, [record], 7, set())
        del record["original_sha"], record["original_size"]
        self.assertEqual(check_batch(entry, [record], 7, set()), 0)
        with self.assertRaises(ValueError):
            check_batch(dict(entry, id="gbif-extension"), [record], 7, set())

    def test_report_does_not_disclose_identities_or_species_locations(self):
        record = private_record()
        summary = coverage([record, dict(record, state="different"), dict(record, taxon="Lycodon aulicus")])
        self.assertEqual(summary["species_by_region_count"], {1: 1, 2: 1})
        self.assertEqual(summary["species_with_one_image"], 1)
        self.assertFalse(summary["training_authorized"] or summary["independent_authorized"])
        for secret in ("private", "different", record["sha"], record["original_sha"]):
            self.assertNotIn(secret, json.dumps(summary))
