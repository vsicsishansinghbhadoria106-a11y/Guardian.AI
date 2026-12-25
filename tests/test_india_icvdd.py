import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from training.india_icvdd import V1, BASE, catalogue, reconcile, source, verify


class SourceCatalogue(unittest.TestCase):
    def test_recheck_before_download(self):
        v, name, size, checksum = V1
        record = dict(id=v, conceptrecid="16887543", metadata={
            "license":{"id":"cc-by-4.0"}, "access_right":"open", "doi":f"10.5281/zenodo.{v}"},
            files=[dict(key=name, size=size, checksum="md5:"+checksum,
                        links=dict(self=BASE+str(v)+"/files/"+name+"/content"))])
        self.assertTrue(source(record, V1).startswith(BASE))
        record["metadata"]["access_right"] = "restricted"
        with self.assertRaises(ValueError):
            source(record, V1)
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"archive"
            path.write_bytes(b"fixture")
            spec = (1, "archive", 7, hashlib.md5(b"fixture", usedforsecurity=False).hexdigest())
            self.assertEqual(verify(path, spec), hashlib.sha256(b"fixture").hexdigest())
            path.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                verify(path, spec)

    def test_no_implicit_condition_or_group_from_filename(self):
        data = (b"image_path,text,label,label_id\n"
                b"/photos/IMG20250101110203.jpg,leaf,Tomato_Healthy,2\n"
                b"/photos/IMG20250101110204.jpg,leaf,Tomato_Early_blight,3\n")
        files, report = catalogue(data)
        self.assertEqual(report["filename_days"], {"20250101":2})
        self.assertEqual(report["captions_with_conflicts"], 1)
        self.assertEqual(reconcile(list(files), files)["matched"], 2)
        self.assertEqual(reconcile(list(files)*2, files)["matched"], 0)
        with self.assertRaises(ValueError):
            reconcile(["../x.jpg"], files)
        with self.assertRaises(ValueError):
            catalogue(data.replace(b"blight,3", b"blight,2"))
        with self.assertRaises(ValueError):
            catalogue(data+data.splitlines()[-1])
