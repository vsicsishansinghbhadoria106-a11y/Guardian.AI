import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock
import numpy as np
from PIL import Image

from guardian_ml.runtime import (DOMAINS, UNKNOWN, InvalidBundle, classify, cpu_session,
    decide, digest, image_contract, load_assets, preprocess, probabilities, run_logits, validate_labels)
from guardian_ml.metrics import calibrate, evaluate


class Contracts(unittest.TestCase):
    def setUp(self):
        self.labels = ["a", "b", UNKNOWN]
        self.meta = dict(schema=1, version="1.0.0", domain="crop", size=64, status="validated",
                         input=image_contract(64), output=dict(shape=[1, 3], kind="logits", dtype="float32"),
                         temperature=1., threshold=.7, margin=.1, architecture="fixture",
                         dataset="fixture", license="synthetic", intended_use="test", split_sha256="0"*64)

    def test_disabled(self):
        for domain in (*DOMAINS, "other"):
            self.assertEqual(classify(domain, None).status, "unavailable")

    def test_contract(self):
        x = preprocess(Image.new("RGBA", (13, 30), (255, 80, 0, 255)), 64)
        self.assertEqual(x.shape, (1, 64, 64, 3))
        np.testing.assert_array_equal(x[0, 0, 0], [255, 80, 0])
        stub = Mock()
        stub.get_inputs.return_value = [Mock()]
        for bad in (np.ones((1, 2)), np.ones((1, 3)), np.full((1, 3), np.nan, np.float32)):
            stub.run.return_value = [bad]
            with self.assertRaises(InvalidBundle):
                run_logits(stub, x, self.meta)

    def test_rejection(self):
        for labels in (["a", "b"], ["A", "a", UNKNOWN], ["a ", "b", UNKNOWN]):
            with self.assertRaises(InvalidBundle):
                validate_labels(labels)
        for row, status in [([.5, .5, 0], "uncertain"), ([.38, .35, .27], "uncertain"),
                            ([.01, .04, .95], "unsupported"), ([.1, .85, .05], "accepted")]:
            d = decide(np.array(row), self.labels, .7, .1)
            self.assertEqual(d.status, status)
            self.assertEqual(d.label, "b" if status == "accepted" else None)
        with self.assertRaises(InvalidBundle):
            probabilities([[1, 2, 3]], 0)

    def test_tamper_detection(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            def save(name, value):
                raw = json.dumps(value).encode()
                (root / name).write_bytes(raw)
                return digest(raw)
            m = self.meta
            m["model_sha256"] = save("model.onnx", "test-only")
            m["labels_sha256"] = save("labels.json", self.labels)
            m["evaluation_sha256"] = save("evaluation.json", dict(independent_review="passed",
                unknown_review="passed", model_sha256=m["model_sha256"], split_sha256=m["split_sha256"]))
            release = ("1.0.0", save("manifest.json", m))
            self.assertEqual(load_assets(root, "crop", release)[1], tuple(self.labels))
            for name in ("manifest.json", "evaluation.json", "labels.json", "model.onnx"):
                path = root / name
                raw = path.read_bytes()
                path.write_bytes(raw + b" ")
                with self.assertRaises(InvalidBundle):
                    load_assets(root, "crop", release)
                path.write_bytes(raw)
            for key, val in [("status", "candidate"), ("threshold", -1), ("size", 128), ("domain", "oral")]:
                changed = dict(m, **{key: val})
                with self.assertRaises(InvalidBundle):
                    load_assets(root, "crop", ("1.0.0", save("manifest.json", changed)))

    def test_metrics(self):
        x = [[4, 0, 0], [2, 2, 0], [0, 0, 5], [5, 0, 0]]
        y = [0, 1, 2, 2]
        fit = calibrate(x, y)
        self.assertLessEqual(fit["nll_after"], fit["nll_before"])
        report = evaluate(x, y, self.labels, 1., .7, .15)
        self.assertEqual(report["unknown_false_acceptance"], .5)
        self.assertEqual(report["known_coverage"], .5)
        self.assertEqual(report["after_rejection"]["confusion"], [[1, 0, 0], [0, 0, 1], [1, 0, 1]])

    def test_real_cpu_graph(self):
        try:
            import onnx
            import onnxruntime
        except ImportError:
            self.skipTest("optional ONNX test tools missing")
        h = onnx.helper
        shape = lambda name, dims: h.make_tensor_value_info(name, onnx.TensorProto.FLOAT, dims)
        graph = h.make_graph([h.make_node("ReduceMean", ["x"], ["y"], axes=[1, 2], keepdims=0)],
                             "color-means", [shape("x", [1, 64, 64, 3])], [shape("y", [1, 3])])
        raw = h.make_model(graph, ir_version=9, opset_imports=[h.make_opsetid("", 17)]).SerializeToString()
        session = cpu_session(raw, self.meta)
        self.assertEqual(session.get_providers(), ["CPUExecutionProvider"])
        x = preprocess(Image.new("RGB", (64, 64), (20, 40, 50)), 64)
        np.testing.assert_allclose(run_logits(session, x, self.meta), [[20, 40, 50]])
