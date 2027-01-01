from io import BytesIO
import json
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageOps

from training import india_crop_copies as copies
from test_india_khetleaf import fixture


def jpeg(img, quality):
    stream = BytesIO()
    img.save(stream, format="JPEG", quality=quality)
    return stream.getvalue()


class TomatoCopies(unittest.TestCase):
    def test_counts_original_entries_once_across_sources(self):
        rng = np.random.default_rng(2026)
        img = Image.fromarray(rng.integers(256, size=(18,25,3), dtype=np.uint8)).resize(
            (344,260), Image.Resampling.BILINEAR)
        raw = jpeg(img, 95)
        mirror = jpeg(ImageOps.mirror(img).resize((236,174), Image.Resampling.BILINEAR), 79)
        report = copies.compare({"one":[("folder",raw), ("folder",raw)], "two":[("other",mirror)]})
        self.assertEqual(report["direct"]["files"], 2)
        self.assertEqual(report["direct"]["cross_source"], 0)
        self.assertEqual(report["orientations"], dict(families=1, files=3, cross_source=1,
                         multi_folder=1, families_by_source={"one":1, "two":1}))
        self.assertFalse(report["training_authorized"])
        self.assertNotIn("dhash", json.dumps(report))

    def test_publisher_holdouts_stay_closed(self):
        archive, docs = fixture()
        with archive, patch.object(copies.kh, "_metadata", return_value=docs), \
                patch.object(archive, "read", wraps=archive.read) as reader:
            report = copies.compare({"sample":copies._training(archive)})
            reader.assert_called_once_with(copies.kh.PREFIX+"images/A/a.jpg")
            self.assertEqual(report["orientations"]["files"], 0)

    def test_cannot_scan_unpinned_archives(self):
        with patch.object(copies, "verify_local", side_effect=ValueError("changed")), \
                patch.object(copies, "_sikkim") as reader, self.assertRaisesRegex(ValueError,"changed"):
            copies.audit()
        reader.assert_not_called()
        with patch.object(copies, "verify_local"), patch.object(copies.kh, "verify", return_value="bad"), \
                patch.object(copies, "ZipFile") as opener, self.assertRaisesRegex(ValueError,"KhetLeaf"):
            copies.audit()
        opener.assert_not_called()
