import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from guardian_ml.runtime import digest, image_contract
from training.india_evaluation import validation_report, check_candidates
from training.india_policy import audit
from test_india_policy import fixture, pin


class IndiaEvaluation(unittest.TestCase):
    def test_denominators_and_states(self):
        plan = fixture()
        rows = [r for r in plan["rows"] if r["split"] == "validation"]
        outputs = dict(zip((r["sha256"] for r in rows), [[8,0,0,0], None, [1,1,1,1], [8,0,0,0]]))
        with pin(plan):
            report = validation_report(plan, outputs, temperature=1)
            json.dumps(report, allow_nan=False)
            self.assertEqual(report["n"], 4)
            self.assertEqual(report["scored"], 3)
            self.assertEqual(report["final"]["accepted_accuracy"]["rate"], .5)
            self.assertEqual(report["final"]["false_acceptance"]["rate"], 1)
            self.assertEqual(report["final"]["false_rejection"]["rate"], 2/3)
            self.assertEqual(report["confident_errors"]["rate"], .25)
            self.assertEqual(report["after"]["n"], 3)
            self.assertEqual(report["by_state"]["MH"]["groups"], 4)
            self.assertIsNone(report["raw"]["supported_macro_f1"])
            self.assertEqual(sum(map(sum, report["final"]["confusion"])), 4)
            self.assertAlmostEqual(report["final"]["supported_macro_f1"], 2/9)

    def test_cannot_inject_test_or_hide_failures(self):
        plan = fixture("skin")
        outputs = {r["sha256"]: None for r in plan["rows"] if r["split"] == "validation"}
        with pin(plan):
            report = validation_report(plan, outputs, temperature=1)
            self.assertEqual(report["by_state"], {})
            self.assertIsNone(report["raw"])
            self.assertIsNone(report["final"]["accepted_accuracy"]["rate"])
            self.assertEqual(report["final"]["false_rejection"]["rate"], 1)
            for wrong in (dict(outputs, extra=None), {}, {**outputs, plan["rows"][-1]["sha256"]: None},
                          {**outputs, next(iter(outputs)): [1,2]}, {**outputs, next(iter(outputs)): [1,2,float("nan")]}):
                with self.assertRaises(ValueError):
                    validation_report(plan, wrong, temperature=1)
            with self.assertRaises(ValueError):
                validation_report(plan, outputs, temperature=1, margin=float("nan"))

    def test_reject_identical_binaries_and_label_swap(self):
        with TemporaryDirectory() as tmp:
            entries, pins = [], {}
            for domain in ("oral", "skin"):
                plan = fixture(domain)
                folder = Path(tmp)/domain
                folder.mkdir()
                with pin(plan):
                    pins[domain] = audit(plan)["plan_sha256"]
                entries.append((plan, folder))
                raw = json.dumps(plan["labels"]).encode()
                meta = dict(domain=domain, status="candidate", version="0.1.0", schema=1,
                    size=224, input=image_contract(224), temperature=1., threshold=.75, margin=.15,
                    output=dict(shape=[1,3], dtype="float32", kind="logits"), split_sha256=pins[domain],
                    labels_sha256=digest(raw), model_sha256=digest(b"test"), architecture="fixture",
                    dataset="fixture", intended_use="test", license="fixture")
                (folder/"model.onnx").write_bytes(b"test")
                (folder/"manifest.json").write_text(json.dumps(meta))
                (folder/"labels.json").write_bytes(raw)
            with unittest.mock.patch("training.india_policy.APPROVED", pins):
                self.assertIn("skin", check_candidates(entries[1:]))
                with self.assertRaisesRegex(ValueError, "Repeated"):
                    check_candidates(entries)
                swapped = b'["two","one","__unknown__"]'
                (folder/"labels.json").write_bytes(swapped)
                meta["labels_sha256"] = digest(swapped)
                (folder/"manifest.json").write_text(json.dumps(meta))
                with self.assertRaisesRegex(ValueError, "label order"):
                    check_candidates(entries[1:])
