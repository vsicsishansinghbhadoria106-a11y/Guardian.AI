from io import BytesIO
from unittest import TestCase
from unittest.mock import patch
import numpy as np
from PIL import Image

from training.assam_overlap import compare, fingerprints, inspect_photo
from training.data import fingerprint


def encode(img, fmt):
    b = BytesIO()
    img.save(b, format=fmt)
    return b.getvalue()


class AssamOverlap(TestCase):
    def test_matches_existing_fingerprint_and_transforms(self):
        rng = np.random.default_rng(12)
        raw = Image.fromarray(rng.integers(0,256,(352,460,3),dtype=np.uint8))
        jpeg = encode(raw, "JPEG")
        mask = encode(Image.new("L",raw.size), "PNG")
        pixel, hashes = inspect_photo(jpeg,mask)
        prior, dh = fingerprint(BytesIO(jpeg))
        self.assertEqual(prior,pixel)
        self.assertIn(dh,hashes)
        with Image.open(BytesIO(jpeg)) as original:
            rotated = original.transpose(Image.Transpose.ROTATE_90)
            flipped = original.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            for view in (rotated,flipped):
                old, variant = fingerprints(view)
                self.assertNotEqual(pixel,old)
                self.assertTrue(variant & hashes)

    def test_mask_and_size_fail_closed(self):
        jpeg = encode(Image.new("RGB",(60,90)), "JPEG")
        mask = encode(Image.new("L",(60,90)), "PNG")
        with self.assertRaises(ValueError):
            inspect_photo(jpeg,encode(Image.new("L",(60,91)), "PNG"))
        with self.assertRaises(ValueError):
            inspect_photo(mask,mask)
        with patch("training.assam_overlap.MAX_PIXELS", 5000):
            self.assertIsNone(inspect_photo(jpeg,mask))

    def test_only_aggregate_flags_leave_check(self):
        old = [("known",0)]
        current = [("known",{1}),("candidate",{15}),("repeat",{2**60-1}),("repeat",{2**60-1})]
        result = compare(old,current)
        self.assertEqual(result["possible_prior_overlap"],2)
        self.assertEqual(result["exact_prior_matches"],1)
        self.assertEqual(result["repeated_new_pixels"],1)
        self.assertEqual(result["possible_internal_relatives"],4)
        self.assertNotIn("candidate",str(result))
