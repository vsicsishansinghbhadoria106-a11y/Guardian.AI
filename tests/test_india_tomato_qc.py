"""Synthetic only. Never perform a network request or inspect a real archive."""
from dataclasses import replace
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np
from PIL import Image

from training import india_crop_fetch as fetch
from training import india_tomato_qc as qc


class Response(BytesIO):
    def __init__(self, raw, span=None):
        super().__init__(raw)
        self.status = 206 if span else 200
        self.headers = {"Content-Range": span} if span else {}

    def geturl(self):
        return "https://example.invalid/synthetic"


def jpeg(size=240, constant=None):
    pixels = np.random.default_rng(123).integers(256, size=(size, size, 3), dtype="uint8")
    if constant is not None:
        pixels.fill(constant)
    buffer = BytesIO()
    exif = Image.Exif()
    exif[272] = "test camera identity"
    Image.fromarray(pixels).save(buffer, format="JPEG", exif=exif)
    return buffer.getvalue()


class CropFetch(unittest.TestCase):
    def test_verified_cache_metadata_and_partial_resume(self):
        raw = b"synthetic source"
        spec = replace(fetch.RELEASES["sikkim"], size=len(raw), sha256=sha256(raw).hexdigest())
        with TemporaryDirectory() as tmp, patch.dict(fetch.RELEASES, sikkim=spec), \
                patch.object(fetch, "review", return_value={"archive_verified": False}) as review:
            root = Path(tmp)
            with patch.object(fetch, "urlopen", return_value=Response(raw[:5])), \
                    self.assertRaisesRegex(ValueError, "Interrupted"):
                fetch.acquire("sikkim", root)
            target = root/"sikkim-v3"/spec.name
            self.assertFalse(target.exists())
            span = f"bytes 5-{len(raw)-1}/{len(raw)}"
            with patch.object(fetch, "urlopen", return_value=Response(raw[5:], span)) as get:
                self.assertTrue(fetch.acquire("sikkim", root)["archive_verified"])
                request = get.call_args.args[0]
                self.assertEqual(request.get_header("Range"), "bytes=5-")
                self.assertTrue(request.full_url.startswith(fetch.ROOT+"/public-files/datasets/"))
            self.assertEqual(target.read_bytes(), raw)
            with patch.object(fetch, "urlopen", side_effect=AssertionError("unexpected network")):
                self.assertTrue(fetch.acquire("sikkim", root)["archive_verified"])
            self.assertEqual(review.call_count, 3)

    def test_prefix_replay_wrong_range_and_digest(self):
        raw = b"fixture"
        spec = replace(fetch.RELEASES["dapoli"], size=len(raw), sha256=sha256(raw).hexdigest())
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"test"
            partial = path.with_name("test.partial")
            partial.write_bytes(raw[:2])
            for response in (Response(raw, "bytes 0-6/7"), Response(b"different")):
                with patch.object(fetch, "urlopen", return_value=response), self.assertRaises(ValueError):
                    fetch._transfer(spec, path)
                self.assertEqual(partial.read_bytes(), raw[:2])
            with patch.object(fetch, "urlopen", return_value=Response(raw)):
                fetch._transfer(spec, path)
            self.assertEqual(path.read_bytes(), raw)
            with patch.object(fetch, "urlopen", return_value=Response(b"invalid")), \
                    self.assertRaisesRegex(ValueError, "SHA-256"):
                fetch._transfer(spec, Path(tmp)/"wrong")
            self.assertFalse((Path(tmp)/"wrong").exists())

    def test_no_transfer_when_rights_or_review_fails(self):
        with patch.object(fetch, "review", side_effect=ValueError("rights")), \
                patch.object(fetch, "urlopen") as get, self.assertRaises(ValueError):
            fetch.acquire("sikkim")
        get.assert_not_called()


class TomatoSourceQuality(unittest.TestCase):
    def test_duplicate_families_tags_and_quality_are_aggregate_only(self):
        original = jpeg()
        result = qc.summarize([("early", original), ("late", original),
                               ("healthy", jpeg(190)), ("other", jpeg(constant=4))])
        self.assertEqual(result["distinct_sha256"], 3)
        self.assertEqual(result["distinct_pixels"], 3)
        self.assertGreaterEqual(result["multi_folder_files"], 2)
        self.assertEqual(result["folders"]["early"]["with_camera_model"], 1)
        self.assertEqual(result["folders"]["healthy"]["input_checks"],
                         {"160": {"pass": 1}, "224": {"small": 1}})
        self.assertEqual(result["folders"]["other"]["input_checks"]["160"], {"exposure": 1})
        self.assertNotIn("test camera", json.dumps(result))
        self.assertNotIn(sha256(original).hexdigest(), json.dumps(result))
        self.assertFalse(result["training_authorized"] or result["verified_plant_groups"])

    def test_zip_is_verified_before_any_reads_and_excludes_other_crops(self):
        with TemporaryDirectory() as tmp, patch.object(qc, "FOLDERS", {"Tomato_healthy": 1}):
            spec = qc.RELEASES["sikkim"]
            p = Path(tmp)/"sikkim-v3"/spec.name
            p.parent.mkdir()
            with ZipFile(p, "w") as z:
                z.writestr(str(qc.SIKKIM/"Tomato_healthy"/"photo.jpeg"), jpeg())
                z.writestr(str(qc.SIKKIM/"Pepper_healthy"/"pepper.jpg"), b"never read")
                z.writestr("Potato/labels.xlsx", b"never read")
            with self.assertRaises(ValueError), patch.object(qc, "ZipFile") as reader:
                qc.audit("sikkim", Path(tmp))
            reader.assert_not_called()
            spec = replace(spec, size=p.stat().st_size, sha256=sha256(p.read_bytes()).hexdigest())
            with patch.dict(qc.RELEASES, sikkim=spec):
                result = qc.audit("sikkim", Path(tmp))
                self.assertEqual(result["files"], 1)
            with ZipFile(p, "a") as z:
                z.writestr(str(qc.SIKKIM/"Tomato_healthy"/"other.jpg"), jpeg())
            with self.assertRaisesRegex(ValueError, "counts"):
                list(qc._sikkim(p))

    def test_dapoli_streaming_requires_all_regular_members(self):
        import sys
        from types import SimpleNamespace

        photo = jpeg()
        name = "Real world data/Alternaria/both.jpg"
        member = dict(filename=name, uncompressed=len(photo), is_file=True,
                      is_directory=False, is_symlink=False)
        class Archive:
            def __init__(self, *args, **kwargs):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return None

            def list(self):
                return [SimpleNamespace(**member)]

            def archiveinfo(self):
                return SimpleNamespace(blocks=1)

            def extractall(self, factory):
                with factory.create(name) as stream:
                    stream.write(photo[:20])
                    stream.write(photo[20:])

        modules = {"py7zr": SimpleNamespace(SevenZipFile=Archive),
                   "py7zr.io": SimpleNamespace(WriterFactory=object)}
        with patch.dict(sys.modules, modules), patch.object(qc, "DAPOLI", {"Alternaria": 1}):
            self.assertEqual(qc._summary(qc._dapoli(None))["files"], 1)
            for change in (dict(is_symlink=True), dict(uncompressed=len(photo)-1),
                           dict(uncompressed=len(photo)+1), dict(filename="../Alternaria/photo.jpg")):
                original = member
                member = dict(original, **change)
                with self.assertRaises(ValueError):
                    qc._dapoli(None)
                member = original

    def test_input_limits_never_silently_remove_photos(self):
        class Oversized:
            format = "JPEG"
            size = width, height = 5000, 5000
            def getexif(self):
                return Image.Exif()

            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

        with patch.object(qc.Image, "open", return_value=Oversized()), \
                patch.object(qc, "fingerprint", side_effect=AssertionError("decoding")):
            result = qc.summarize([("unknown", b"image")])
            self.assertEqual(result["files"], 1)
            self.assertEqual(result["decoded"], 0)
            self.assertEqual(result["folders"]["unknown"]["input_checks"]["224"], {"oversized": 1})

    def test_cross_archive_overlap_counts_only_decoded_pixel_candidates(self):
        a = dict(group="a", pixels="x", dhash=0)
        b = dict(group="b", pixels="y", dhash=15)
        result = qc._cross({"one": [a, {"group": "oversized"}], "two": [a, b]})
        self.assertEqual(result["shared_sha256"], 1)
        self.assertEqual(result["shared_pixels"], 1)
        self.assertEqual(result["decoded"], 3)
        self.assertEqual(result["candidate_files"], 3)
        self.assertEqual(result["candidate_families"], 1)
        self.assertEqual(result["verified_plant_groups"], 0)
