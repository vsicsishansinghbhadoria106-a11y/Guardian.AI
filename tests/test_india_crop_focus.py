from io import BytesIO
import json
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

from training import india_crop_focus as focus


class TomatoFocus(unittest.TestCase):
    def test_paired_views_and_counts(self):
        data = np.random.default_rng(2026).integers(256, size=(320,448,3), dtype=np.uint8)
        stream = BytesIO()
        Image.fromarray(data).save(stream, format="JPEG")
        raw = stream.getvalue()
        report = focus.summarize([raw])
        self.assertEqual(report["originals"], 1)
        self.assertFalse(report["training_authorized"] or report["model_invocations"])
        for size in focus.SIZES:
            table = report["by_size"][str(size)]
            self.assertEqual(set(table), {"original","horizontal","defocus","upsampled","jpeg_control"})
            self.assertEqual(table["jpeg_control"]["new_flags_vs_control"], 0)
            self.assertEqual(table["original"]["runtime_pass"], 1)
            for values in table.values():
                self.assertLessEqual(values["new_flags_vs_control"], values["additional_focus_flags"])
                self.assertLessEqual(values["additional_focus_flags"], values["runtime_pass"])
        json.dumps(report, allow_nan=False)

    def test_edges_are_replicated_without_wrapping(self):
        x = np.zeros((3,8,3), dtype=np.uint8)
        x[:,0] = 90
        actual = np.asarray(focus._horizontal(Image.fromarray(x), 1))
        self.assertEqual(actual[0,:,0].tolist(), [60,30,0,0,0,0,0,0])

    def test_archive_check_first(self):
        with patch.object(focus, "verify_local", side_effect=ValueError("changed")), \
                patch.object(focus, "_sikkim") as reader, self.assertRaisesRegex(ValueError, "changed"):
            focus.audit()
        reader.assert_not_called()
        with self.assertRaises(ValueError):
            focus.summarize([])
