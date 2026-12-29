"""Keep the runtime contract strict when tf2onnx leaves unused captured constants."""
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless

from training.field_eval import finalize_graph


@skipUnless(find_spec("onnx"), "export environment only")
class ExportPorts(TestCase):
    def graph(self, name, used=False):
        from onnx import TensorProto, helper
        def port(key, size):
            return helper.make_tensor_value_info(key, TensorProto.FLOAT, [1, size, size, 3])
        node = helper.make_node("Add", ["rgb", name], ["out"]) if used else helper.make_node(
            "Identity", ["rgb"], ["out"])
        return helper.make_model(helper.make_graph([node], "cnn", [port("rgb", 8), port(name, 1)],
                                                    [port("out", 8)]))

    def test_only_disconnected_captures_are_removed(self):
        import onnx
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"model.onnx"
            for suffix in ("Sub/y", "Sqrt/x"):
                name = f"model_1/normalization_1/{suffix}:0"
                onnx.save(self.graph(name), path)
                finalize_graph(path)
                self.assertEqual([v.name for v in onnx.load(path).graph.input], ["rgb"])
                finalize_graph(path)
                for graph in (self.graph(name, True), self.graph("unknown")):
                    onnx.save(graph, path)
                    before = path.read_bytes()
                    with self.assertRaises(ValueError):
                        finalize_graph(path)
                    self.assertEqual(before, path.read_bytes())

    def test_embedded_checker_is_self_contained(self):
        import onnx
        from training.build_india_notebooks import graph_check
        module = {}
        exec(graph_check(), module)
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"model.onnx"
            onnx.save(self.graph("model/normalization_1/Sub/y:0"), path)
            module["finalize_graph"](path)
            self.assertEqual([v.name for v in onnx.load(path).graph.input], ["rgb"])
            onnx.save(self.graph("model/normalization_1/Sqrt/x:0", used=True), path)
            with self.assertRaisesRegex(ValueError, "connected auxiliary"):
                module["finalize_graph"](path)

    def test_india_export_validates_graph_before_returning(self):
        from unittest.mock import patch
        import onnx
        from training.india_runner import export_fp32

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root/"model.onnx"
            name = "model_1/normalization_1/Sub/y:0"
            reference = object()

            def write(base, params, cfg, bundle):
                onnx.save(self.graph(name, used=base), bundle/"model.onnx")
                return reference

            with patch("training.export.write_float", side_effect=write):
                self.assertIs(export_fp32(False, {}, None, root), reference)
                self.assertEqual([v.name for v in onnx.load(path).graph.input], ["rgb"])
                with self.assertRaisesRegex(ValueError, "connected auxiliary"):
                    export_fp32(True, {}, None, root)
