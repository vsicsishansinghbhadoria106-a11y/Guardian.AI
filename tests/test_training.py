from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from PIL import Image

from guardian_ml.runtime import UNKNOWN
from training.data import build_splits, components, split_hash
from training.fit import Experiment, fit_head

LABELS = ("early", "healthy", UNKNOWN)


class DataTests(unittest.TestCase):
    def test_transitive_near_duplicates(self):
        rows = [dict(dhash=code, pixels=i, group=i) for i, code in enumerate([0, 15, 255, 2**64 - 1])]
        self.assertEqual(sorted(map(len, components(rows))), [1, 3])

    def test_reproducibility_and_exclusion(self):
        with TemporaryDirectory() as t:
            root = Path(t)
            items = []
            rng = np.random.default_rng(77)
            for label in LABELS:
                for i in range(12):
                    path = f"{label}-{i}.png"
                    items.append(dict(path=path, label=label, group=path, pool="test" if i >= 10 else "train"))
                    Image.fromarray(rng.integers(0, 255, (48, 48, 3), dtype=np.uint8)).save(root / path)
            # Conflicting exact duplicates are both quarantined.
            (root / items[-1]["path"]).write_bytes((root / items[0]["path"]).read_bytes())
            a, removed = build_splits(root, items, LABELS)
            b, _ = build_splits(root, items[::-1], LABELS)
            self.assertEqual(split_hash(a), split_hash(b))
            self.assertEqual(removed["conflicting_group"], 2)
            self.assertEqual(len(a), len(items)-2)
            items[0]["path"] = "../escape"
            with self.assertRaises(ValueError):
                build_splits(root, items, LABELS)

    def test_resume_preserves_optimizer_and_schedule(self):
        rng = np.random.default_rng(5)
        train = rng.normal(size=(120, 9)).astype("float32"), np.tile(np.arange(3), 40)
        valid = rng.normal(size=(30, 9)).astype("float32"), np.tile(np.arange(3), 10)
        cfg = Experiment("crop", "synthetic", "fixture", LABELS, epochs=9)
        with TemporaryDirectory() as a, TemporaryDirectory() as b:
            fit_head(train, valid, cfg, Path(a), until=2)
            resume = fit_head(train, valid, cfg, Path(a))[2]
            normal = fit_head(train, valid, cfg, Path(b))[2]
            for key in normal:
                np.testing.assert_array_equal(resume[key], normal[key])
