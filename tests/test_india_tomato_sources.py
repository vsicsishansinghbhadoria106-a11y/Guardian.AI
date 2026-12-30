from io import BytesIO
from hashlib import sha256
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from zipfile import ZipFile
import zlib

from training import india_tomato_sources as src


HEADER = "image_file,crop,diagnosis,details,country,state\n"


class SourceChecks(unittest.TestCase):
    def test_photo_count_conflicts_and_foreign_exclusion(self):
        rows = ["images/00001.jpg,Tomato,Healthy,hidden,India,Bihar"] * 2 + [
            "images/00002.jpg,Tomato,Early Blight; Other,hidden,India,Bihar",
            "images/00002.jpg,Tomato,Other; Early Blight,hidden,India,Bihar",
            "images/00003.jpg,Tomato,Late Blight,hidden,India,Odisha",
            "images/00003.jpg,Potato,Late Blight,hidden,India,Odisha",
            "images/00004.jpg,Tomato,Late Blight,hidden,Ethiopia,Other"]
        result = src.annotations((HEADER+"\n".join(rows)).encode())
        self.assertEqual(result, src.annotations((HEADER+"\n".join(reversed(rows))).encode()))
        self.assertEqual(result["photo_records"], 4)
        self.assertEqual(result["tomato_records"], 3)
        self.assertEqual(result["different_crop_or_diagnosis"], 1)
        self.assertEqual(result["tomato_labels"], {"Healthy":1, "mixed_blight":1, "review_disagreement":1})
        self.assertNotIn("hidden", json.dumps(result))
        self.assertNotIn(".jpg", json.dumps(result))
        self.assertFalse(result["training_authorized"] or result["verified_capture_locations"])

    def test_reject_corrupt_or_ambiguous_metadata(self):
        row = "images/00001.jpg,Tomato,Healthy,,India,Bihar\n"
        for value in ("", HEADER, HEADER+row.replace("images/", "../"),
                      HEADER+row+row.replace("Bihar", "Odisha"), HEADER+row.replace("Healthy",";")):
            with self.assertRaises(ValueError):
                src.annotations(value.encode())

    def test_zip_overlap_counts_use_both_crc_and_size(self):
        data = BytesIO()
        with ZipFile(data, "w") as archive:
            archive.writestr("root/Raw/Tomato leaf - Google Search/synthetic.jpg", b"mock")
            archive.writestr("root/Pepper/p.jpg", b"mock")
            archive.writestr("root/Tomato/readme.md", b"mock")
            offset = archive.start_dir
        raw = data.getvalue()
        for size, matches in ((4,1), (5,0)):
            result = src.contents(raw[offset:], len(raw), {(zlib.crc32(b"mock"),size)})
            self.assertEqual(result["image_entries"], 2)
            self.assertEqual(result["tomato_entries"], 1)
            self.assertEqual(result["search_named_entries"], {"Raw":1})
            self.assertEqual(sum(result["historical_crc_size_matches"].values()), matches)
            self.assertEqual(result["verified_originals"], 0)

    def test_no_full_download_or_tampered_index(self):
        for status, span, body in [(200, "", b"mock"), (206, "bytes 1-4/9", b"mock"),
                                   (206, "bytes 5-8/9", b"oops"), (206, "bytes 5-8/9", b"mock")]:
            stream = BytesIO(body)
            stream.status = status
            stream.headers = {"Content-Range":span}
            stream.geturl = lambda: "https://example.invalid/file"
            with patch.object(src, "urlopen", return_value=stream):
                args = stream.geturl(), 4, sha256(b"mock").hexdigest(), 9
                if status == 206 and span == "bytes 5-8/9" and body == b"mock":
                    self.assertEqual(src._read(*args), body)
                else:
                    with self.assertRaises(ValueError):
                        src._read(*args)

    def test_catalogue_only(self):
        inventory = json.loads(Path("training/india_inventory.json").read_bytes())
        entries = {r["id"]:r for r in inventory["datasets"]}
        for key in ("digital-green", "agroguard", "tricrop"):
            row = entries[key]
            self.assertEqual(row["verified_originals"], 0)
            self.assertFalse(row["allowed_roles"] or row["training_ready"] or row["independent_ready"])
            self.assertIsNone(row["country"])
        data = entries["digital-green"]["registration_audit"]
        self.assertEqual(sum(data["tomato_labels"].values()), data["tomato_records"])
        self.assertEqual(sum(data["tomato_registration_states"].values()), data["tomato_records"])
        self.assertEqual(data["verified_capture_locations"], 0)
        self.assertEqual(entries["digital-green"]["revision"], src.REVISION)
        for name, pin in src.INDEXES.items():
            info = entries[name.split("-")[0]]["directories"][name]
            self.assertEqual(info["directory_sha256"], pin[-1])
            self.assertEqual(sum(info["folder_entries"].values()), info["tomato_entries"])
