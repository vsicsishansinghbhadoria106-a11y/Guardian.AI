"""Calibration-only tomato fixtures. No photo files or reserve outcomes."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from guardian_ml.metrics import calibrate
from training import india_evaluation as ev
from training.fit import Experiment
from training.india_runner import train_one
from test_india_crop import study
from test_india_policy import pin


def burst(plan, copies=15):
    """An overrepresented plant on a single calibration farm."""
    original = next(r for r in plan["rows"] if r["split"] == "calibration")
    for i in range(copies):
        d = sha256(f"extra-{i}".encode()).hexdigest()
        plan["rows"].append(dict(original, sha256=d, pixels=d, dhash=d[:16], parent=d))
    return original


def example_scores(rows, labels, plant):
    y = np.array([labels.index(r["label"]) for r in rows])
    logits = np.eye(len(labels))[y]*4.
    for i, row in enumerate(rows):
        if row["plant"] == plant:
            logits[i] = [0.,4.,0.,0.]
    return logits, y


class TomatoCalibration(unittest.TestCase):
    def test_only_screened_calibration_rows_and_ordered_features(self):
        plan = study()
        extra = burst(plan, 2)
        allowed = {r["sha256"] for r in plan["rows"] if r["split"] == "calibration"}
        def screen(path, size):
            self.assertIn(path.name, allowed)
            self.assertEqual(size, 160)
            return None, "contrast" if path.name == extra["sha256"] else None

        with patch.object(ev, "crop_validation_input", side_effect=screen) as reader:
            with self.assertRaisesRegex(ValueError, "pin"):
                ev.crop_calibration_rows(plan, ".", 160)
            reader.assert_not_called()
            with pin(plan):
                sample = ev.crop_calibration_rows(plan, ".", 160)
                plan["rows"].reverse()
                self.assertEqual(ev.crop_calibration_rows(plan, ".", 160), sample)
        rows, representatives, counts = sample
        self.assertEqual(counts["retakes"], {"contrast":1})
        self.assertEqual(counts["submitted"], 10)
        self.assertEqual(counts["usable"], 9)
        self.assertEqual(counts["plants"], 8)
        self.assertEqual(len({rows[i]["plant"] for i in representatives}), 8)
        self.assertNotIn(extra["sha256"], [r["path"] for r in rows])
        labels = plan["labels"]
        x,y = example_scores(rows, labels, extra["plant"])
        self.assertNotIn(extra["plant"], json.dumps(ev.crop_temperature(sample,x,y,labels)))
        for a,b in [(x[:-1], y[:-1]), (x, (y+1)%4), (x[:,:3], y), (x,y.astype(float))]:
            with self.assertRaisesRegex(ValueError,"order"):
                ev.crop_temperature(sample,a,b,labels)

    def test_single_farm_after_retake_stops_before_encoder(self):
        plan = study()
        row = next(r for r in plan["rows"] if r["split"]=="calibration")
        cfg = Experiment("crop","synthetic","fixture",tuple(plan["labels"]))
        train = [r["sha256"] for r in plan["rows"] if r["split"]=="train"]
        def screen(path, size):
            return None, "exposure" if path.name == row["sha256"] else None
        with TemporaryDirectory() as folder, pin(plan), patch("training.fit.encoder") as encoder, \
                patch.object(ev, "crop_validation_input", side_effect=screen):
            with self.assertRaisesRegex(ValueError,"usable field farms"):
                train_one(plan, Path(folder), cfg, train, "field","MobileNetV3Small",Path(folder)/"job")
            self.assertFalse((Path(folder)/"job").exists())
            encoder.assert_not_called()

    def test_controlled_and_ambiguous_calibration_rejected(self):
        plan = study()
        row = burst(plan, 1)
        with patch.object(ev, "crop_validation_input", return_value=(None, None)):
            row["source"] = "paper"
            with pin(plan), self.assertRaisesRegex(ValueError,"field photographs"):
                ev.crop_calibration_rows(plan, ".", 160)
            row["source"] = "sample"
            row["label"] = plan["labels"][2]
            with pin(plan), self.assertRaisesRegex(ValueError,"Contradictory"):
                ev.crop_calibration_rows(plan, ".", 160)

    def test_burst_sensitivity_never_selects_temperature(self):
        def evaluate(n):
            plan = study()
            row = burst(plan, n)
            with pin(plan), patch.object(ev, "crop_validation_input", return_value=(None, None)):
                sample = ev.crop_calibration_rows(plan, ".", 160)
            x,y = example_scores(sample[0], plan["labels"], row["plant"])
            report = ev.crop_temperature(sample, x, y, plan["labels"])
            self.assertEqual(report["temperature"], calibrate(x,y)["temperature"])
            return report
        plain, repeated = evaluate(0), evaluate(15)
        self.assertNotEqual(plain["temperature"], repeated["temperature"])
        self.assertEqual(plain["temperature"], repeated["one_per_plant"]["temperature"])

    def test_confident_unknown_errors_and_reliability_reconcile(self):
        plan = study()
        rows = [r for r in plan["rows"] if r["split"] == "validation"]
        # Wrong, correct, close to threshold, unsupported accepted as healthy.
        outputs = dict(zip((r["sha256"] for r in rows), [
            [0,0,500,0], [0,15,0,0], [0,0,3,0], [0,0,9,0],
            None, [0,0,0,0], [0,0,0,12], [0,0,0,9]]))
        with pin(plan):
            report = ev.validation_report(plan, outputs, temperature=1.1)
        high = report["high_confidence"]
        self.assertEqual(high["confusion"][3][2], 1)
        self.assertEqual(high["accepted_error"]["rate"], 2/3)
        self.assertEqual(report["confident_errors"]["rate"], 2/8)
        for stage, bins in report["reliability"].items():
            self.assertEqual(len(bins), 10)
            self.assertEqual(sum(b["count"] for b in bins), report["scored"])
            self.assertGreater(bins[-1]["count"], 0)
            ece = sum(b["count"] * abs(b["accuracy"] - b["mean_confidence"])
                      for b in bins if b["count"]) / report["scored"]
            self.assertAlmostEqual(ece, report[stage]["ece10"])
        json.dumps(report, allow_nan=False)
