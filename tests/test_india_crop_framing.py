import json
import unittest
from unittest.mock import patch

from PIL import Image

from training import india_crop_framing as framing


class CropFraming(unittest.TestCase):
    def test_geometry_and_input_are_consistent_in_both_orientations(self):
        wide = Image.new("RGB", (600, 300), "black")
        wide.paste("white", (300, 0, 600, 300))
        result = framing.measure(wide)
        wide.getexif()[274] = 6
        rotated = framing.measure(wide)
        self.assertEqual(result, rotated)
        self.assertEqual(result["center_crop_loss"], .5)
        self.assertEqual(result["stretch_ratio"], 2.)
        for size, stats in result["sizes"].items():
            self.assertEqual(stats["short_side"], int(size)//2)
            self.assertEqual(stats["padding_fraction"], .5)
            self.assertTrue(stats["content_pass"] and stats["stretch_pass"])

    def test_padding_can_mask_quality_failure(self):
        rows = [framing.measure(Image.new("RGB", (300,600), (84,84,84))),
                framing.measure(Image.new("RGB", (300,300), (84,84,84)))]
        report = framing._summary(rows)
        self.assertEqual(report["crop_removes_at_least_third"], 1)
        self.assertEqual(report["crop_removes_at_least_quarter"], 1)
        for counts in report["by_size"].values():
            self.assertEqual(counts["content_pass"], 0)
            self.assertEqual(counts["stretch_pass"], 0)
            self.assertEqual(counts["padding_masks_failure"], 1)
            self.assertEqual(counts["under_128"], 1)
        self.assertNotIn("pixels", json.dumps(report))

    def test_never_upsample_or_process_unverified_archive(self):
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            framing.measure(Image.new("RGB", (223, 600)))
        with patch.object(framing, "verify_local", side_effect=ValueError("archive")), \
                patch.object(framing, "_sikkim") as read, self.assertRaisesRegex(ValueError, "archive"):
            framing.audit()
        read.assert_not_called()
