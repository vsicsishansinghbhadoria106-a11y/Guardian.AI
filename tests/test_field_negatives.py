import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np

from training.field_negatives import CATEGORIES, LABELS, UNKNOWN, recipes, read_cache, check_files
from training.fit import checkpoint
from training.cohorts import split_hash


def examples():
    rows = []
    def add(source, label, category):
        key = f"{len(rows):05d}"
        rows.append(dict(source=source, label=label, group=key, path=key,
                         sha256=key, split="train", category=category))
    for name in sorted(CATEGORIES):
        for _ in range(7):
            add("oi", UNKNOWN, name)
    for label in LABELS:
        for _ in range(10):
            add("slif", label, label)
        for _ in range(45):
            add("pv", label, label)
    return rows


class NegativeStudyTests(unittest.TestCase):
    def test_pairing_and_field_exclusions(self):
        arms, val, cal = recipes(examples())
        first, second = arms["original"], arms["diverse"]
        self.assertEqual([i["label"] for i in first], [i["label"] for i in second])
        changed = [(a,b) for a,b in zip(first,second) if a != b]
        self.assertEqual(len(changed), 42)
        self.assertTrue(all(a["source"]=="pv" and b["source"]=="oi" and b["label"]==UNKNOWN
                            for a,b in changed))
        self.assertEqual({b["category"] for a,b in changed}, CATEGORIES)
        self.assertFalse({i["group"] for i in first+second} & {i["group"] for i in val+cal})
        self.assertFalse({i["group"] for i in val} & {i["group"] for i in cal})

    def test_reject_bad_membership(self):
        for bad in [dict(split="locked"), dict(group="00001"), dict(category="unexpected"),
                    dict(label="healthy")]:
            rows = examples()
            rows[0].update(bad)
            with self.assertRaises(ValueError):
                recipes(rows)

    def test_cache_identity_views_and_rejection(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            batch = examples()[:2]
            x = np.arange(4*576).reshape(4,576)
            checkpoint(root/"train-0.npz", group=split_hash(batch), x=x)
            entries = read_cache(root, batch, "train")
            np.testing.assert_array_equal(entries[batch[0]["sha256"]], x[::2])
            with self.assertRaises(ValueError):
                read_cache(root, batch[::-1], "train")
            with self.assertRaises(ValueError):
                read_cache(root, batch, "locked")
            with self.assertRaises(ValueError):
                check_files(root, "stale")
