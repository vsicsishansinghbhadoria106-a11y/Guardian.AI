from datetime import datetime, timedelta
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from training import india_sikkim_review as sk


def rows():
    start = datetime(2024, 2, 29, 23, 59, 40)
    return [dict(key=str(i), camera=camera, when=None if seconds is None else
                 start + timedelta(seconds=seconds), folder=f"private-{i}")
            for i, (camera, seconds) in enumerate([
                ("model", 0), ("model", 30), ("model", 60),
                ("different", 0), ("", 0), ("model", None)])]


class SikkimCapture(unittest.TestCase):
    def test_only_direct_pairs_inclusive_and_same_model(self):
        result, peers = sk.screen(rows())
        self.assertEqual(result["usable"], 4)
        self.assertEqual(result["local_dates"], 2)
        self.assertEqual(result["windows_seconds"]["30"],
                         dict(pairs=2, photos=3, different_folders=2))
        self.assertEqual(result["windows_seconds"]["120"]["pairs"], 3)
        self.assertEqual(peers, {"0":["1"], "1":["0","2"], "2":["1"], "3":[], "4":[], "5":[]})
        self.assertEqual(result, sk.screen(rows()[::-1])[0])
        self.assertEqual(result["verified_plant_groups"], 0)
        self.assertFalse(result["training_authorized"])
        for value in ("private-", "2024", '"model"'):
            self.assertNotIn(value, json.dumps(result))
        for invalid in ([], rows()*2):
            with self.assertRaises(ValueError):
                sk.screen(invalid)

    def test_never_fall_back_to_modified_time(self):
        with patch.object(sk.Image, "open") as opener:
            exif = opener.return_value.__enter__.return_value.getexif.return_value
            exif.get.side_effect = {272:"model", 306:"2021:01:01 11:00:00"}.get
            for original in (None, "invalid", "2021:02:29 11:00:00"):
                exif.get_ifd.return_value = {36867: original}
                self.assertIsNone(sk._observation("folder", b"fixture")["when"])

    def test_blank_local_request_has_no_labels_and_never_overwrites(self):
        with TemporaryDirectory() as tmp, patch.object(sk, "verify_local") as verify, \
                patch.object(sk, "_sikkim", return_value=[("folder", b"input")]*6), \
                patch.object(sk, "_observation", side_effect=rows()*2):
            out = Path(tmp)/"review.json"
            sk.review(out)
            verify.assert_called_once()
            raw = out.read_text(encoding="utf8")
            self.assertNotIn("private-", raw)
            self.assertNotIn("model", raw)
            for row in json.loads(raw)["requests"]:
                for key in ("farm", "plant", "session", "parent", "pathology_review",
                            "reference_label", "capture_evidence"):
                    self.assertIsNone(row[key])
                self.assertNotIn("split", row)
            with self.assertRaises(FileExistsError):
                sk.review(out)
            self.assertEqual(raw, out.read_text(encoding="utf8"))


class EvidenceCheck(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.form = Path(tmp.name) / "review.json"
        self.folder = Path(tmp.name) / "evidence"
        self.folder.mkdir()
        self.digest = lambda x: sk.sha256(x.encode()).hexdigest()
        a, b = self.digest("a"), self.digest("b")
        mocked = patch.object(sk, "_snapshot", return_value=({}, {a:[b], b:[a]}))
        self.addCleanup(mocked.stop)
        mocked.start()
        sk.review(self.form)
        self.raw = self.form.read_bytes()
        self.record = json.loads(self.raw)
        self.rows = self.record["requests"]

    def submit(self, row):
        doc = b"Synthetic capture and pathology document"
        key = sk.sha256(doc).hexdigest()
        (self.folder / key).write_bytes(doc)
        row.update(plant=self.digest("plant"), farm=self.digest("farm"),
                   session=self.digest("session"), parent=self.digest("parent"),
                   reference_label="healthy", pathology_review=key, capture_evidence=key)

    def check(self):
        self.form.write_text(json.dumps(self.record), encoding="utf8")
        return sk.check(self.form)

    def test_aggregate_only_and_never_self_approves(self):
        self.assertEqual(sk.check(self.form)["pending"], 2)
        self.assertEqual(self.form.read_bytes(), self.raw)
        self.submit(self.rows[0])
        self.assertEqual(self.check()["pending"], 1)
        self.submit(self.rows[1])
        result = self.check()
        self.assertEqual(result["submitted_counts"]["healthy"], dict(photos=2, plants=1, farms=1))
        self.assertEqual(result["documents"], 1)
        self.assertFalse(result["training_authorized"] or result["verified_plant_groups"])
        self.assertNotIn(self.digest("plant"), json.dumps(result))
        self.assertNotIn(self.rows[0]["pathology_review"], json.dumps(result))

    def test_source_peers_and_file_set_bound_to_archive(self):
        for change in (dict(source="another"), dict(archive_sha256="0"*64),
                       dict(requests=self.rows[:1]), dict(requests=self.rows*2)):
            self.form.write_text(json.dumps(dict(self.record, **change)), encoding="utf8")
            with self.assertRaises(ValueError):
                sk.check(self.form)
        self.form.write_text('{"source":"first","source":"other"}', encoding="utf8")
        with self.assertRaisesRegex(ValueError, "Duplicate worksheet"):
            sk.check(self.form)
        for change in (dict(split="train"), dict(review_alongside=[]),
                       dict(sha256=self.digest("extra")), dict(person="private")):
            self.record["requests"] = [self.rows[0], dict(self.rows[1], **change)]
            with self.assertRaises(ValueError):
                self.check()

    def test_only_bound_evidence_and_pseudonymous_groups(self):
        self.submit(self.rows[0])
        for change in (dict(farm="private"), dict(plant=None), dict(pathology_review=None),
                       dict(capture_evidence="../../file"), dict(reference_label="uncertain"),
                       dict(capture_evidence=self.rows[1]["sha256"])):
            self.record["requests"] = [dict(self.rows[0], **change), self.rows[1]]
            with self.assertRaises(ValueError):
                self.check()
        self.record["requests"] = self.rows
        path = self.folder / self.rows[0]["pathology_review"]
        path.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "checksum"):
            self.check()
        self.rows[0].update(capture_evidence=self.digest("missing"),
                            pathology_review=self.digest("missing"))
        with self.assertRaises(ValueError):
            self.check()

    def test_contradictions_stop_reconciliation(self):
        for row in self.rows:
            self.submit(row)
        self.rows[1]["reference_label"] = "early_blight"
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            self.check()
        self.rows[1].update(reference_label="healthy", farm=self.digest("other"))
        with self.assertRaisesRegex(ValueError, "Inconsistent"):
            self.check()
