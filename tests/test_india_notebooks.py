from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from training import build_india_notebooks as nb


class IndiaNotebooks(unittest.TestCase):
    def test_run_all_stops_before_install_or_network(self):
        for domain in nb.TITLE:
            book = json.loads(nb.path(domain).read_text(encoding="utf8"))
            self.assertEqual(book, nb.build(domain))
            original = Path.cwd()
            env, log = {}, io.StringIO()
            with TemporaryDirectory() as tmp:
                try:
                    with patch("subprocess.Popen", side_effect=AssertionError("unexpected process")), \
                         patch("urllib.request.urlopen", side_effect=AssertionError("unexpected network")), \
                         redirect_stdout(log):
                        for cell in book["cells"]:
                            if cell["cell_type"] != "code":
                                continue
                            self.assertEqual(cell["outputs"], [])
                            self.assertIsNone(cell["execution_count"])
                            source = "".join(cell["source"])
                            if source.startswith("%%writefile "):
                                header, body = source.split("\n",1)
                                name = header.split(" ",1)[1]
                                if name.endswith(".py"):
                                    compile(body, name, "exec")
                                Path(name).write_text(body, encoding="utf8")
                                continue
                            source = source.replace("Path('/content/guardian_india')", "Path("+repr(tmp)+")")
                            exec(compile(source, domain, "exec"), env)
                    check = (Path(tmp)/domain/"training"/"field_eval.py").read_text(encoding="utf8")
                    self.assertEqual(check.strip(), nb.graph_check())
                    self.assertNotIn("independent_once", check)
                    self.assertFalse(env["completed"])
                    self.assertFalse(env["OPEN_LOCK"])
                    self.assertEqual(env["DOMAIN"], domain)
                    self.assertIn("Training paused", log.getvalue())
                    self.assertFalse((Path(tmp)/domain/"research").exists())
                finally:
                    os.chdir(original)
