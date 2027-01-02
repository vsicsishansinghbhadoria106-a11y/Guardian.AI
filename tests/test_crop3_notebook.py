import ast
import json
import unittest
from training import build_crop3_notebook as n


class Notebook(unittest.TestCase):
    def test_rebuild_cells_and_child_scripts(self):
        book=json.loads(n.FILE.read_text(encoding="utf8"))
        built=json.loads(n.build())
        # Compression versions can differ. Test uncompressed, allowlisted content.
        import base64, hashlib, zipfile, io
        for version in (book,built):
            for cell in version["cells"]:
                if cell["cell_type"]!="code":
                    continue
                text="".join(cell["source"])
                tree=ast.parse(text)
                for item in ast.walk(tree):
                    if isinstance(item,ast.Call) and isinstance(item.func,ast.Name) and item.func.id=="run":
                        if ast.literal_eval(item.args[0])=="-c":
                            compile(ast.literal_eval(item.args[1]),"child","exec")
                if "blob=base64" in text:
                    data=base64.b64decode(text.split("b64decode('")[1].split("'")[0],validate=True)
                    self.assertIn(hashlib.sha256(data).hexdigest(),text)
                    with zipfile.ZipFile(io.BytesIO(data)) as archive:
                        self.assertEqual({p:archive.read(p) for p in archive.namelist()},n.source())
                    cell["source"]=[s for s in cell["source"] if "blob=base64" not in s and "hexdigest()!=" not in s]
        self.assertEqual(book,built)
