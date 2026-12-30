from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from PIL import Image

from test_india_crop import study
from test_india_policy import digest, pin
from training.data import fingerprint
from training.india_source_probe import run


def training_only(root, different=False):
    plan = study()
    for n, row in enumerate(plan["rows"]):
        if row["split"] != "train" or row["label"] == "__unknown__":
            continue
        controlled = row["source"] == "paper"
        data = np.random.default_rng(n).integers(0, 40, (160, 160, 3), dtype=np.uint8)
        # Separate both feature families. A brightness shift alone leaves
        # standard deviations dominated by random JPEG noise.
        if controlled:
            data = 100 + 3*data
        out = BytesIO()
        exif = Image.Exif()
        exif[272] = "other" if controlled and different else "Private Model"
        Image.fromarray(data).save(out, format="JPEG", exif=exif)
        row["sha256"] = sha256(out.getvalue()).hexdigest()
        row["pixels"], dhash = fingerprint(out)
        row["dhash"] = f"{dhash:016x}"
        (root/row["sha256"]).write_bytes(out.getvalue())
    return plan


class SourceProbe(unittest.TestCase):
    def test_synthetic_contrast_and_only_training_store(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = training_only(root)
            with pin(plan):
                result = run(plan, root)
                plan["rows"].reverse()
                self.assertEqual(run(plan, root), result)
                self.assertEqual(result["pairs"], 6)
                self.assertEqual(result["minimum_fit_pairs"], 5)
                self.assertEqual(result["correct"], {"border": 12, "center": 12})
                self.assertNotIn("private model", json.dumps(result).lower())
                next(root.iterdir()).write_bytes(b"damaged")
                with self.assertRaisesRegex(ValueError, "Changed training original"):
                    run(plan, root)

    def test_requires_shared_camera_and_unseen_farms(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = training_only(root, different=True)
            with pin(plan), self.assertRaisesRegex(ValueError, "camera overlap"):
                run(plan, root)
            plan = training_only(root)
            for row in plan["rows"]:
                if row["split"] == "train":
                    row["session"] = digest("one shared capture session")
            with pin(plan), self.assertRaisesRegex(ValueError, "session to farm"):
                run(plan, root)

    def test_paired_farms_cannot_remove_a_whole_class(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = training_only(root)
            # Valid individual sessions, but each early-blight pair spans
            # both farms. Holding either pair out leaves no training pair.
            for source in ("sample", "paper"):
                rows = [r for r in plan["rows"] if r["split"] == "train"
                        and r["label"] == "early_blight" and r["source"] == source]
                rows.sort(key=lambda r: r["sha256"], reverse=source == "paper")
                for i, row in enumerate(rows):
                    row["farm"] = digest("farm " + str(i))
            with pin(plan), self.assertRaisesRegex(ValueError, "related farms"):
                run(plan, root)

    def test_session_can_link_two_otherwise_distinct_farms(self):
        from training.india_source_probe import _blocks
        rows = [row for row in study()["rows"] if row["split"] == "train"]
        rows[0]["farm"] = rows[1]["farm"]
        rows[1]["session"] = rows[2]["session"]
        blocks = _blocks(rows)
        self.assertEqual(blocks[rows[0]["sha256"]], blocks[rows[2]["sha256"]])
        self.assertNotEqual(blocks[rows[0]["sha256"]], blocks[rows[3]["sha256"]])

    def test_approval_before_files(self):
        with self.assertRaisesRegex(ValueError, "pin"):
            run(study(), None)
        plan = study()
        plan["sources"]["paper"]["identifier"] += "/23969986"
        with pin(plan), self.assertRaisesRegex(ValueError, "Quarantined"):
            run(plan, None)
