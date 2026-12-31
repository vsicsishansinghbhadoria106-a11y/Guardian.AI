import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from training.india_icvdd import V1, BASE, catalogue, reconcile, source, verify, temporal_probe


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

    def test_filename_cues_are_separate_from_ground_truth(self):
        files = {"IMG20250429110001.jpg":"Tomato_Healthy",
                 "IMG20250429110006.jpg":"Tomato_Early_blight",
                 "IMG20250429110011.jpg":"Tomato_Healthy"}
        result = temporal_probe(files, gaps=(4,5))
        self.assertEqual(result["4"]["blocks"],3)
        self.assertEqual(result["5"],dict(blocks=1,largest=3,mixed_labels=1))
        with self.assertRaises(ValueError):
            temporal_probe({"undated.jpg":"Tomato_Healthy"})

    def test_truncated_http_chunk_resumes_at_existing_boundary(self):
        from http.client import IncompleteRead
        from io import BytesIO
        from unittest.mock import patch
        from training.india_icvdd import acquire_reviewed

        class Range(BytesIO):
            status = 206

            headers = {"Content-Range":"bytes 2-6/7"}

            def read(self, size=-1):
                if self.getvalue() == b"xt":
                    raise IncompleteRead(b"xt", 3)
                return super().read(size)

        spec = (1, "archive", 7, hashlib.md5(b"fixture", usedforsecurity=False).hexdigest())
        url = BASE + "1/files/archive/content"
        with TemporaryDirectory() as tmp, patch("training.india_icvdd.time.sleep"), patch(
                "training.india_icvdd.urlopen",
                side_effect=[BytesIO(b"{}"), Range(b"xt"), Range(b"xture")]) as fetch:
            root = Path(tmp)
            (root / "archive.partial").write_bytes(b"fi")
            path = acquire_reviewed(spec, root, lambda record, spec: url)
            self.assertEqual([c.args[0].get_header("Range") for c in fetch.call_args_list[1:]],
                             ["bytes=2-6", "bytes=2-6"])
            self.assertEqual(path.read_bytes(), b"fixture")
