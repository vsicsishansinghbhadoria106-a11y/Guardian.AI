import ast
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from training.build_field_notebooks import ROOT, output
from training.build_studies import STUDIES, build_study
from training.notebook_runtime import RUNNER


class Studies(TestCase):
    def test_embedded_cells_and_isolation(self):
        for key in STUDIES:
            with self.subTest(key=key):
                book = json.loads(output(key).read_text(encoding="utf8"))
                self.assertEqual(build_study(key), book)
                code = []
                for cell in book["cells"]:
                    if cell["cell_type"] != "code":
                        continue
                    source = "".join(cell["source"])
                    self.assertIsNone(cell["execution_count"])
                    self.assertEqual(cell["outputs"], [])
                    if source.startswith("%%writefile "):
                        magic, body = source.split("\n",1)
                        path = ROOT/magic.split()[1]
                        self.assertEqual(body, path.read_text(encoding="utf8").rstrip())
                        if path.suffix == ".py":
                            ast.parse(body)
                        continue
                    code.append(source)
                    for call in ast.walk(ast.parse(source)):
                        if isinstance(call, ast.Call) and getattr(call.func,"id",None) == "script":
                            ast.parse(ast.literal_eval(call.args[0]))
                cells = "\n".join(code)
                self.assertIn(RUNNER, cells)
                self.assertNotIn("final_test(", cells)
                self.assertNotIn("OPEN_LOCK", cells)
                if key in ("Oral_Conditions","Skin_Expanded"):
                    self.assertNotIn("drive.mount", cells)
                else:
                    self.assertIn("USE_DRIVE = False", cells)

    def test_every_notebook_uses_streaming_runner(self):
        for path in (ROOT/"notebooks").glob("Guardian_AI_*.ipynb"):
            book = json.loads(path.read_text(encoding="utf8"))
            self.assertTrue(any(RUNNER in "".join(c["source"]) for c in book["cells"]), path)

    def test_baseline_multiline_report_and_warning(self):
        from training.build_notebook import build
        cell = "".join(build()["cells"][-1]["source"])
        def simulate(*args):
            print("A warning before the benchmark")
            print(json.dumps({"threads":args[-1]}, indent=2))
        original = Path.cwd()
        with TemporaryDirectory() as tmp:
            try:
                os.chdir(tmp)
                folder = Path(tmp)
                for name in ("fp32","int8"):
                    (folder/name).mkdir()
                root = folder/"data/plantvillage/raw/color/Tomato___Early_blight"
                root.mkdir(parents=True)
                (root/"placeholder.jpg").touch()
                exec(cell, dict(Path=Path, PY="python", folder=folder, run=simulate, USE_DRIVE=False, json=json))
                for kind in ("fp32","int8"):
                    for n in (1,2):
                        report = json.loads((folder/kind/f"colab_cpu_{n}.json").read_text())
                        self.assertEqual(report["threads"],n)
            finally:
                os.chdir(original)
