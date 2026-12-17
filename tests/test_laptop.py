"""Local research validation without real images, graph loading or network access."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from guardian_ml.runtime import UNKNOWN, digest
from training.data import split_hash
from training.laptop import verify


class EvidenceTests(TestCase):
    def test_report_must_match_the_actual_test_partition(self):
        labels = ["first", "second", UNKNOWN]
        rows = [dict(label=y, split=s, group=f"{s}-{y}", pixels=f"{s}-{y}")
                for y in labels
                for s in ["train", "validation", "calibration", "test"]]
        # Use distinct 64-bit patterns with large Hamming distances.
        for i, row in enumerate(rows):
            row["dhash"] = int(digest(str(i).encode())[:16], 16)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "fp32"
            folder.mkdir()
            def put(path, data):
                raw = json.dumps(data).encode()
                path.write_bytes(raw)
                return digest(raw)
            sha = split_hash(rows)
            put(root / "splits.json", rows)
            put(root / "experiment.json", dict(config=dict(labels=labels, domain="reptile"), split_sha256=sha))
            put(root / "comparison.json", {"winner": "fixture"})
            meta = dict(architecture="fixture", precision="fp32", status="candidate",
                        domain="reptile", labels_sha256=put(folder / "labels.json", labels),
                        split_sha256=sha, model_sha256=put(folder / "model.onnx", "fixture"))
            for bad in [False, True]:
                test_rows = [r for r in rows if r["split"] == ("train" if bad else "test")]
                report = dict(locked_test={"evaluation_sha256": split_hash(test_rows)},
                              split_sha256=sha, model_sha256=meta["model_sha256"])
                meta["evaluation_sha256"] = put(folder / "evaluation.json", report)
                put(folder / "manifest.json", meta)
                if bad:
                    with self.assertRaisesRegex(ValueError, "Results"):
                        verify(root)
                else:
                    with patch("builtins.print"):
                        verify(root)
