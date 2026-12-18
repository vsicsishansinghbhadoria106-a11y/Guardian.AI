import ast
from contextlib import redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from training.build_field_notebooks import TITLES, ROOT, build, files, output


class ResearchNotebooks(unittest.TestCase):
    def test_round_trip_and_cells(self):
        for key in TITLES:
            with self.subTest(key=key):
                book = json.loads(output(key).read_text(encoding="utf8"))
                self.assertEqual(book, build(key))
                self.assertEqual(len({c["id"] for c in book["cells"]}), len(book["cells"]))
                embedded = []
                for cell in book["cells"]:
                    if cell["cell_type"] != "code":
                        continue
                    self.assertEqual(cell["outputs"], [])
                    self.assertIsNone(cell["execution_count"])
                    source = "".join(cell["source"])
                    if source.startswith("%%writefile "):
                        name, body = source.split("\n",1)
                        name = name.split()[1]
                        embedded.append(name)
                        self.assertEqual(body, (ROOT/name).read_text(encoding="utf8").rstrip())
                        continue
                    tree = ast.parse(source)
                    for node in ast.walk(tree):
                        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "script":
                            ast.parse(ast.literal_eval(node.args[0]))
                self.assertEqual(embedded, files(key))

    def test_colab_runner_forwards_output_and_stops_on_failure(self):
        # Colab captures Python's stdout, but can drop inherited process streams.
        cell = next("".join(c["source"]) for c in build("Crop_Field")["cells"]
                    if "def run(*args):" in "".join(c["source"]))
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()) as log:
            scope = dict(BASE=Path(tmp), os=os, subprocess=subprocess)
            exec(cell.split("if not PY.exists():")[0], scope)
            scope["PY"] = sys.executable
            scope["script"]("import os; assert 'PYTHONPATH' not in os.environ; print('benchmark ready')")
            self.assertIn("benchmark ready", log.getvalue())
            with self.assertRaisesRegex(RuntimeError, "status 7") as failure:
                scope["script"]("import sys; print('checksum failed https://example.invalid/?token=private', "
                                "file=sys.stderr); sys.exit(7)")
            self.assertIn("checksum failed", log.getvalue())
            self.assertNotIn("private", log.getvalue() + str(failure.exception))
            self.assertNotIn("sys.exit", str(failure.exception))

    def test_no_automatic_unlock_or_patient_drive_mount(self):
        for key in TITLES:
            source = "\n".join("".join(c["source"]) for c in build(key)["cells"])
            if key == "Crop_Field":
                self.assertIn("OPEN_LOCK = False", source)
                self.assertIn("if OPEN_LOCK:", source)
                self.assertIn("field-study", source)
            else:
                self.assertNotIn("drive.mount", source)
                self.assertNotIn("final_test(", source)
