"""Validate the deliverable even on machines without Colab or a GPU."""
import ast
import json
import unittest

from training.build_notebook import build, OUTPUT


class NotebookTests(unittest.TestCase):
    def test_standalone_notebook_matches_source(self):
        nb = json.loads(OUTPUT.read_text(encoding="utf8"))
        self.assertEqual(nb, build())
        for c in nb["cells"]:
            if c["cell_type"] != "code":
                continue
            self.assertEqual(c["outputs"], [])
            text = "".join(c["source"])
            if text.startswith("%%writefile"):
                cmd, text = text.split("\n", 1)
                if cmd.endswith(".txt"):
                    continue
            ast.parse(text)
        try:
            import nbformat
        except ImportError:
            return
        nbformat.validate(nb)
