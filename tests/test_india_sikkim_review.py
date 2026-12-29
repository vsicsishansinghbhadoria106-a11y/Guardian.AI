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
