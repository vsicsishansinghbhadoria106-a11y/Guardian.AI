from io import BytesIO
from pathlib import Path
from subprocess import CalledProcessError
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

from training import india_size_bench as sizing


class SyntheticTiming(unittest.TestCase):
    def test_repeatable_synthetic_input_and_quality_checks(self):
        frame = sizing.sample()
        self.assertEqual(frame, sizing.sample())
        for size in sizing.SIZES:
            array = sizing.checked_input(frame, size)
            self.assertEqual(array.shape, (1, size, size, 3))
            self.assertEqual(array.dtype, np.float32)
        for w in (120, 512):
            raw = BytesIO()
            Image.new("RGB", (w, w), (100, 100, 100)).save(raw, format="JPEG")
            with self.assertRaises(ValueError):
                sizing.checked_input(raw.getvalue(), 160)

    def test_missing_and_modified_weights_stop_before_export(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError):
                sizing.check_cache(root)
            (root/"models").mkdir()
            for name, _ in sizing.CACHE.values():
                (root/"models"/name).write_bytes(b"fixture")
            with self.assertRaises(ValueError):
                sizing.check_cache(root)

    def test_nonfinite_wrong_shape_and_changed_logits_fail(self):
        good = np.zeros((1, 4), dtype=np.float32)
        self.assertEqual(sizing.parity(good, good), 0.)
        for bad in (np.zeros((1, 3)), np.ones((1, 4)), np.full((1, 4), np.nan)):
            with self.assertRaises(ValueError):
                sizing.parity(good, bad)

    def test_isolated_workers_and_temporary_exports(self):
        with patch.object(sizing, "check_cache"), patch.object(sizing.subprocess, "run") as spawn:
            sizing.run()
            calls = spawn.call_args_list
            self.assertEqual(len(calls), 9)
            self.assertTrue(all(call.kwargs["check"] for call in calls))
            self.assertFalse(Path(calls[0].args[0][-1]).exists())
            self.assertEqual({tuple(c.args[0][-3:]) for c in calls[1:]},
                             {(k, str(s), str(t)) for k in sizing.CACHE
                              for s in sizing.SIZES for t in (1, 2)})
            spawn.side_effect = CalledProcessError(1, "synthetic")
            with self.assertRaises(CalledProcessError):
                sizing.run()
