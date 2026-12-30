"""Synthetic India tomato development comparisons. No real model training or reserve files."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

from guardian_ml.runtime import digest, image_contract
from training import india_crop_pair as pair
from training.data import split_hash
from test_india_crop import study
from test_india_policy import pin


def synthetic(plan):
    answers = {}
    for row in plan["rows"]:
        if row["split"] == "validation":
            answers[row["sha256"]] = (np.eye(4)[pair.LABELS.index(row["label"])]*12).tolist()
    return {160: dict(answers), 224: dict(answers)}


class TomatoPair(unittest.TestCase):
    def test_closed_before_disk_or_network(self):
        with patch.object(pair,"download",side_effect=AssertionError("network")):
            self.assertFalse(pair.run(None)["ready"])
            with patch.object(pair,"readiness",return_value={"ready":True}), \
                    patch.object(pair,"JOBS",{"crop":{}}), self.assertRaisesRegex(ValueError,"reviewed"):
                pair.run(None)

    def test_paired_validation_counts_quality_and_unknowns(self):
        plan = study()
        scores = synthetic(plan)
        early, late, healthy, unknown = list(scores[160])[:4]
        scores[224][early] = None
        scores[224][unknown] = [9,0,0,0]
        scores[160][healthy] = [0,0,0,0]
        with pin(plan):
            report = pair.compare(plan, scores, {160:1.,224:1.5})
            plan["rows"].reverse()
            reverse = pair.compare(plan, scores, {160:1.,224:1.5})
        self.assertEqual(report["paired"], reverse["paired"])
        self.assertEqual(report["independent_test"], "locked")
        self.assertEqual(report["paired"]["farms"], 8)
        self.assertEqual(sum(report["transitions"].values()), 8)
        large = report["validation"]["224"]
        self.assertEqual(large["scored"],7)
        self.assertEqual(large["decisions"]["quality"],1)
        self.assertAlmostEqual(large["final"]["accepted_accuracy"]["rate"],5/6)
        self.assertAlmostEqual(large["final"]["false_rejection"]["rate"],1/6)
        self.assertEqual(report["paired"]["metrics"]["false_acceptance"]["delta"],.5)
        unknown = report["farm_sensitivity"]["classes"]["__unknown__"]
        self.assertEqual(unknown["false_acceptance"], [0., .5])
        self.assertEqual(unknown["highest_farm_false_acceptance"], [0., 1.])
        self.assertEqual(report["paired"]["metrics"]["recall_early_blight"]["delta"],-.5)
        self.assertEqual(report["paired"]["metrics"]["supported_coverage"]["delta"],0.)
        self.assertNotIn(early,json.dumps(report, allow_nan=False))

    def test_never_allow_clinical_locked_or_unreviewed_members(self):
        plan = study()
        scores = synthetic(plan)
        temps = {160:1.,224:1.}
        with self.assertRaisesRegex(ValueError,"pin"):
            pair.compare(plan,scores,temps)
        with pin(plan):
            for row in plan["rows"]:
                if row["split"] == "validation":
                    continue
                other = synthetic(plan)
                other[160][row["sha256"]] = [0,0,0,0]
                with self.assertRaisesRegex(ValueError, "validation outputs"):
                    pair.compare(plan,other,temps)
            with self.assertRaisesRegex(ValueError, "resolutions"):
                pair.compare(plan, {160:scores[160]}, temps)
            with self.assertRaisesRegex(ValueError,"operating"):
                pair.compare(plan, scores, {160:float("nan"),224:1.})
            scores[160][next(iter(scores[160]))] = [1,2]
            with self.assertRaisesRegex(ValueError,"dimensions"):
                pair.compare(plan,scores,temps)

    def test_cluster_intervals_and_missing_denominators(self):
        # All four labels in every farm. Half gain, half lose one true positive.
        farms = np.tile(np.eye(4,dtype=int),(12,2,1,1))
        farms[:6,0,0,:] = [0,0,0,1]
        farms[6:,1,0,:] = [0,0,0,1]
        r = pair._paired(farms)["metrics"]
        self.assertEqual(r["supported_macro_f1"]["valid_draws"],10_000)
        self.assertEqual(r["recall_early_blight"]["delta"],0.)
        low, high = r["recall_early_blight"]["ci95"]
        self.assertLess(low,0.)
        self.assertGreater(high,0.)
        self.assertIsNone(r["false_acceptance"]["ci95"])
        farms[:,1,:,:] = 0
        farms[:,1,:,3] = 1
        missing = pair._paired(farms)["metrics"]["accepted_accuracy"]
        self.assertEqual(missing, {"delta":None,"valid_draws":0,"ci95":None})

    def test_predict_validates_identity_and_only_opens_validation(self):
        plan = study()
        selection = ["train"]
        meta = dict(model_sha256=digest(b"fixture"), training_sha256=split_hash(selection),
                    architecture="MobileNetV3Small", size=224, temperature=1., threshold=.75,
                    margin=.15, input=image_contract(224))
        assets = {"manifest.json":json.dumps(meta),"model.onnx":b"fixture"}
        rows = [r for r in plan["rows"] if r["split"]=="validation"]
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            rng = np.random.default_rng(2026)
            for i,row in enumerate(rows):
                n = 190 if i==0 else 240
                pixels = rng.integers(256,size=(n,n,3),dtype=np.uint8)
                if i==1:
                    pixels.fill(3)
                Image.fromarray(pixels).save(root/row["sha256"],format="PNG")
            args = plan, root, SimpleNamespace(size=224), selection, assets, meta["architecture"], 1.
            with patch.object(pair,"cpu_session"), patch.object(pair,"run_logits",
                    return_value=np.zeros((1,4),dtype=np.float32)) as infer:
                scores,_ = pair._predict(*args)
                self.assertEqual(infer.call_count, len(rows)-2)
                self.assertIsNone(scores[rows[0]["sha256"]])
                self.assertIsNone(scores[rows[1]["sha256"]])
                assets["model.onnx"] = b"changed"
                with self.assertRaisesRegex(ValueError, "Changed"):
                    pair._predict(*args)

    def test_synthetic_run_matches_all_arms_and_keeps_only_aggregates(self):
        import sys

        plan = study()
        job = dict(license="synthetic", sha256="a"*64, attribution="fixture",
                   resolution_comparison=True)
        seen = {}
        sample = synthetic(plan)
        def fit(p, root, cfg, selected, arm, architecture, folder):
            pair_key = arm, architecture
            settings = dict(selection=selected, seed=cfg.seed, epochs=cfg.epochs,
                            batch=cfg.batch, labels=cfg.labels, flip=cfg.flip)
            self.assertEqual(seen.setdefault(pair_key,settings), settings)
            return dict(validation=dict(temperature=1.0)), {"model.onnx":folder.name.encode()}

        def predict(p, root, cfg, selected, assets, architecture, temperature):
            return sample[cfg.size], digest(assets["model.onnx"])

        with TemporaryDirectory() as tmp, pin(plan), \
                patch.dict(sys.modules, {"tensorflow":SimpleNamespace(__version__="fixture")}), \
                patch.object(pair,"JOBS",{"crop":job}), \
                patch.object(pair,"readiness",return_value={"ready":True}), \
                patch.object(pair,"download",return_value=None), \
                patch.object(pair,"unpack",return_value=plan), \
                patch.object(pair,"verify_development",return_value={"plan_sha256":"b"*64}), \
                patch.object(pair,"train_one",side_effect=fit) as training, \
                patch.object(pair,"_predict",side_effect=predict), patch.object(pair,"DRAWS",50):
            result = pair.run(Path(tmp))
            files = list(Path(result["directory"]).iterdir())
            self.assertEqual(len(files),6)
            self.assertEqual(training.call_count,12)
            self.assertEqual(len(seen),6)
            for file in files:
                report = json.loads(file.read_text(encoding="utf8"))
                self.assertEqual(set(report["validation"]),{"160","224"})
                self.assertEqual(report["independent_test"],"locked")
                self.assertNotIn(next(iter(sample[160])),file.read_text(encoding="utf8"))
            self.assertFalse(list(Path(tmp).rglob("*.onnx")))

    def test_burst_can_reverse_photo_weighted_comparison(self):
        from test_india_policy import digest
        plan = study()
        a, b = [row for row in plan["rows"] if row["split"] == "validation"
                and row["label"] == "early_blight"]
        for n in range(4):
            # Three more photos from one plant and a distinct plant on the same farm.
            plan["rows"].append(dict(a, sha256=digest(f"photo-{n}"), pixels=digest(f"px-{n}"),
                                     parent=digest(f"original-{n}"), dhash=digest(f"d-{n}")[:16],
                                     plant=a["plant"] if n < 3 else digest("second plant")))
        answers = synthetic(plan)
        answers[160][b["sha256"]] = None
        answers[160][plan["rows"][-1]["sha256"]] = None
        for row in plan["rows"]:
            if row["farm"] == a["farm"]:
                answers[224][row["sha256"]] = None
        with pin(plan), patch.object(pair, "DRAWS", 30):
            report = pair.compare(plan, answers, {160:1., 224:1.})
            plan["rows"].reverse()
            reverse = pair.compare(plan, answers, {160:1., 224:1.})
        self.assertAlmostEqual(report["paired"]["metrics"]["recall_early_blight"]["delta"], -.5)
        sensitivity = report["farm_sensitivity"]
        self.assertEqual(sensitivity, reverse["farm_sensitivity"])
        entry = sensitivity["classes"]["early_blight"]
        self.assertEqual((entry["photos"], entry["plants"], entry["farms"]), (6, 3, 2))
        self.assertEqual(entry["recall"], [.25, .5])
        self.assertEqual(entry["coverage"], entry["recall"])
        self.assertEqual(entry["largest_farm_photo_share"], 5/6)
        self.assertAlmostEqual(sensitivity["delta"], 1/12)
        self.assertTrue(sensitivity["opposite_directions"])
        self.assertNotIn(a["farm"], json.dumps(report, allow_nan=False))

    def test_contradictory_nesting_stops_arms_before_fitting(self):
        for field in ("plant", "session", "parent"):
            plan = study()
            a, b = [r for r in plan["rows"] if r["split"] == "validation"
                    and r["label"] == "early_blight"]
            b[field] = a[field]
            with pin(plan), self.assertRaisesRegex(ValueError, "Inconsistent"):
                pair.matched_arms(plan)
        plan = study()
        plan["sources"]["sample"]["states"].append("TN")
        rows = [r for r in plan["rows"] if r["split"] == "validation"]
        rows[1].update(state="TN", farm=rows[0]["farm"])
        with pin(plan), self.assertRaisesRegex(ValueError, "farm to state"):
            pair.matched_arms(plan)

    def test_stricter_coverage_replay_keeps_unsupported_and_quality_failures(self):
        plan = study()
        answers = synthetic(plan)
        # 160 accepts six supported and one unsupported. 224 withholds two.
        keys = list(answers[160])
        for i, key in enumerate(keys):
            answers[160][key] = (np.array(answers[160][key]) * ((12-i)/12)).tolist()
        answers[160][keys[3]] = [11,0,0,0]
        answers[224][keys[0]] = None
        answers[224][keys[1]] = [0,0,0,0]
        with pin(plan), patch.object(pair,"DRAWS",20):
            r = pair.compare(plan, answers, {160:1.,224:1.})
        self.assertEqual(r["validation"]["160"]["final"]["supported_coverage"]["count"],6)
        paired = r["matched_coverage"]
        self.assertTrue(paired["available"])
        self.assertEqual(paired["supported_accepted"],4)
        smaller, larger = (paired["validation"][n] for n in ("160","224"))
        self.assertGreater(smaller["threshold"], .75)
        self.assertEqual(larger["threshold"], .75)
        self.assertEqual(smaller["final"]["accepted_accuracy"]["rate"], 4/5)
        self.assertEqual(smaller["final"]["false_acceptance"]["count"], 1)
        self.assertEqual(larger["decisions"]["quality"], 1)
        for entry in (smaller, larger):
            self.assertEqual(entry["final"]["supported_coverage"]["rate"], 4/6)
            self.assertEqual(entry["final"]["false_rejection"]["count"], 2)

    def test_matched_coverage_never_breaks_ties_or_rewards_reject_all(self):
        plan = study()
        answers = synthetic(plan)
        with pin(plan), patch.object(pair,"DRAWS",20):
            report = pair.compare(plan, answers, {160:1.,224:1.})
            self.assertEqual(report["matched_coverage"]["supported_accepted"],6)
            answers[160][next(iter(answers[160]))] = None
            report = pair.compare(plan, answers, {160:1.,224:1.})
            self.assertFalse(report["matched_coverage"]["available"])
            answers[160] = dict.fromkeys(answers[160])
            report = pair.compare(plan, answers, {160:1.,224:1.})
            self.assertFalse(report["matched_coverage"]["available"])
            self.assertIsNone(report["validation"]["160"]["final"]["accepted_accuracy"]["rate"])
