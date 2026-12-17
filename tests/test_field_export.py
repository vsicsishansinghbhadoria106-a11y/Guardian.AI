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
