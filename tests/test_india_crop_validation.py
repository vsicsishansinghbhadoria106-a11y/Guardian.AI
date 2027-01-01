"""Synthetic validation and generated-cell checks. No training, network or test pixels."""
from contextlib import redirect_stdout
from io import BytesIO, StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch

import numpy as np
from PIL import Image

from guardian_ml import runtime
from training import build_india_notebooks as nb
from training import fit, india_runner
from training.india_evaluation import crop_validation_input
from training.data import fingerprint
from test_india_policy import digest, fixture, pin


class TomatoValidation(unittest.TestCase):
    def test_retake_decisions_match_offline_runtime(self):
        labels = ("early_blight", "late_blight", "healthy", "__unknown__")
        meta = dict(size=160, temperature=1., threshold=.75, margin=.15)
        rng = np.random.default_rng(42)
        valid = rng.integers(256, size=(224,224,3), dtype=np.uint8)
        test_cases = [(valid[:159], "resolution"), (valid, None)]
        for value, expected in [(12, "exposure"), (230, "exposure"), (128, "contrast")]:
            test_cases.append((np.full_like(valid, value), expected))
        with TemporaryDirectory() as tmp, patch.object(runtime, "RELEASES", {"crop":("test", "fake")}), \
                patch.object(runtime, "_active", return_value=(meta,labels,None)), \
                patch.object(runtime, "run_logits", return_value=np.array([[10,0,0,0]])) as infer:
            path = Path(tmp)/"synthetic.png"
            for pixels, expected in test_cases:
                image = Image.fromarray(pixels)
                image.save(path)
                batch, reason = crop_validation_input(path, 160)
                self.assertEqual(reason, expected)
                self.assertTrue(np.array_equal(batch, runtime.preprocess(image, 160)))
                self.assertEqual(runtime.classify("crop", image).status == "retake", bool(reason))
            self.assertEqual(infer.call_count, 1)

    def test_all_retakes_keep_parity_and_full_denominators_in_runner_and_plot(self):
        def export(base, params, cfg, bundle):
            (bundle/"model.onnx").write_bytes(b"synthetic")
            return lambda batch: logits

        logits = np.array([[10,0,0,0]], dtype=np.float32)
        history = dict(history=np.array([[1,.01,.4,.2]]), best_epoch=1)
        head = (np.zeros((2,4)), np.zeros(4), history)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = fixture(root=root)  # Every validation frame is 40 pixels wide.
            rng = np.random.default_rng(2026)
            calibration = [r for r in plan["rows"] if r["split"] == "calibration"]
            for i, row in enumerate(calibration):
                other = dict(row, **{k:digest(k+"second"+str(i))
                                    for k in ("plant", "session", "farm", "parent")})
                plan["rows"].append(other)
                for item in (row, other):
                    frame = Image.fromarray(rng.integers(256, size=(224,224,3), dtype=np.uint8))
                    buf = BytesIO()
                    frame.save(buf, format="PNG")
                    item["sha256"] = runtime.digest(buf.getvalue())
                    item["pixels"], dh = fingerprint(buf)
                    item["dhash"] = f"{dh:016x}"
                    (root/item["sha256"]).write_bytes(buf.getvalue())

            def features(model, root, rows, cfg, folder, split):
                y = np.array([cfg.labels.index(r["label"]) for r in rows])
                return np.zeros((len(y),2)), y
            cfg = fit.Experiment("crop", "synthetic", "test", tuple(plan["labels"]))
            selected = [r["sha256"] for r in plan["rows"] if r["split"] == "train"]
            with pin(plan), patch.object(fit, "encoder"), patch.object(fit, "fit_head", return_value=head), \
                    patch.object(fit, "features", side_effect=features), \
                    patch.object(india_runner, "export_fp32", side_effect=export), \
                    patch.object(runtime, "cpu_session"), patch.object(runtime, "run_logits", return_value=logits):
                result, _ = india_runner.train_one(plan, root, cfg, selected, "field",
                                                   "MobileNetV3Small", root/"work")
            offline = result["offline_validation"]
            self.assertEqual(result["parity_count"], 4)
            self.assertEqual(result["calibration"]["camera_checks"]["usable"], 8)
            self.assertEqual(result["plant_sensitivity"]["final"], offline["final"])
            self.assertIsNone(offline["high_confidence"]["accepted_error"]["rate"])
            self.assertEqual(result["validation"]["scored"], 4)
            self.assertEqual(result["retake_reasons"], {"resolution":4})
            self.assertEqual(offline["scored"], 0)
            self.assertIsNone(offline["raw"])
            self.assertEqual(offline["final"]["false_rejection"]["rate"], 1.)
            self.assertIsNone(offline["final"]["accepted_accuracy"]["rate"])
            self.assertEqual(offline["final"]["supported_coverage"]["rate"], 0.)
            self.assertNotIn(selected[0], json.dumps(result, allow_nan=False))

            folder = root/"run"
            folder.mkdir()
            (folder/"field-MobileNetV3Small.zip").write_bytes(b"fixture")
            pyplot, files = MagicMock(), MagicMock()
            axes = [MagicMock() for _ in range(3)]
            pyplot.subplots.side_effect = [(MagicMock(), MagicMock()), (MagicMock(), axes)]
            modules = {"matplotlib":MagicMock(pyplot=pyplot), "matplotlib.pyplot":pyplot,
                       "google.colab":MagicMock(files=files)}
            book = json.loads(nb.path("crop").read_bytes())
            plot = next("".join(c["source"]) for c in book["cells"]
                        if "".join(c["source"]).startswith("if completed:"))
            with redirect_stdout(StringIO()), patch.dict("sys.modules", modules):
                exec(compile(plot,"crop plot","exec"), dict(Path=Path, DOMAIN="crop", completed=True,
                     result=dict(run=str(folder), reports=[result])))
            self.assertEqual(axes[1].imshow.call_args.args[0], result["validation"]["raw"]["confusion"])
            self.assertEqual(axes[2].imshow.call_args.args[0], offline["final"]["confusion"])
            self.assertEqual(pyplot.show.call_count, 2)
            files.download.assert_called_once_with(str(root/"run.zip"))
