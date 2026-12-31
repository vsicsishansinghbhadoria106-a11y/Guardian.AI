from io import BytesIO
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np
from PIL import Image

from training import india_khetleaf as kh


def fixture(duplicate=False):
    stream = BytesIO()
    Image.fromarray(np.random.default_rng(0).integers(256, size=(256,256,3), dtype=np.uint8)).save(
        stream, format="JPEG")
    with ZipFile(buf := BytesIO(), "w") as out:
        out.writestr(kh.PREFIX+"images/A/a.jpg", stream.getvalue())
        out.writestr(kh.PREFIX+"images/A/b.jpg", b"must never decode validation")
        out.writestr(kh.PREFIX+"images/A/c.jpg", stream.getvalue() if duplicate else b"locked")
    records = {"metadata/splits.csv":"file,class,split\nimages/A/a.jpg,A,train\n"
               "images/A/b.jpg,A,val\nimages/A/c.jpg,A,test\n",
               "metadata/class_counts.csv":"class,n_images,n_train,n_val,n_test\nA,3,1,1,1\nTOTAL,3,1,1,1\n"}
    return ZipFile(buf), records


class KhetLeaf(unittest.TestCase):
    def test_source_and_ledger_agree(self):
        version, name, size, checksum = kh.SPEC
        url = kh.BASE+str(version)+"/files/"+name+"/content"
        record = dict(id=version, conceptrecid=22937993, files=[dict(
            key=name, size=size, links=dict(self=url), checksum="md5:"+checksum)],
            metadata=dict(doi="10.5281/zenodo.22937994", version="1.0", access_right="open",
                          license=dict(id="cc-by-4.0"),
                          description="GujPlants, Surat and Sabarkantha districts of Gujarat, India"))
        self.assertEqual(kh.source(record), url)
        for mutation in (dict(license=dict(id="different")), dict(description="GujPlants"),
                         dict(access_right="restricted"), dict(version="2.0")):
            with self.assertRaises(ValueError):
                kh.source(dict(record, metadata=dict(record["metadata"], **mutation)))
        record["files"][0]["size"] += 1
        with self.assertRaises(ValueError):
            kh.source(record)

    def test_reads_only_publisher_training_photos(self):
        z, docs = fixture()
        with z, patch.object(kh, "_metadata", return_value=docs), patch.object(z, "read", wraps=z.read) as read:
            report = kh.review_training(z)
            read.assert_called_once_with(kh.PREFIX+"images/A/a.jpg")
            self.assertEqual(report["splits"], {"train":1, "test":1, "val":1})
            self.assertEqual(report["training_qc"]["decoded"], 1)
            self.assertFalse(report["training_authorized"] or report["verified_independent_groups"])
            self.assertNotIn(".jpg", json.dumps(report))

    def test_changed_labels_membership_or_totals(self):
        z, docs = fixture()
        key = "metadata/splits.csv"
        with z:
            for old, new in (("b.jpg","a.jpg"), ("A,val","B,val"), ("train","test"),
                             ("A/a.jpg","../a.jpg"), ("A,test","A,")):
                with self.assertRaises(ValueError):
                    kh.assignments(z, dict(docs, **{key:docs[key].replace(old,new)}))
            with self.assertRaises(ValueError):
                kh.assignments(z, dict(docs, **{key:docs[key].split("images/A/c")[0]}))
        z, docs = fixture(duplicate=True)
        with z, self.assertRaisesRegex(ValueError, "duplicate"):
            kh.assignments(z, docs)

    def test_digest_guard_precedes_any_image_reads(self):
        with patch.object(kh, "verify", return_value="bad"), patch.object(kh, "ZipFile") as opener:
            with self.assertRaisesRegex(ValueError, "archive"):
                kh.audit()
            opener.assert_not_called()
        with ZipFile(BytesIO(), "w") as z:
            z.writestr(kh.PREFIX+"README.md", b"changed")
            with self.assertRaisesRegex(ValueError, "terms"):
                kh._metadata(z)

    def test_ledger_and_per_class_totals(self):
        rows = json.loads(Path("training/india_inventory.json").read_text(encoding="utf8"))["datasets"]
        entry = next(r for r in rows if r["id"] == "khetleaf")
        self.assertEqual(entry["integrity"], dict(size=kh.SPEC[2], md5=kh.SPEC[3], sha256=kh.ARCHIVE_SHA))
        self.assertEqual(sum(entry["split_counts"].values()), sum(entry["distribution"].values()))
        self.assertEqual(len(entry["distribution"]), 17)
        training = entry["training_files_by_class"]
        self.assertEqual(sum(training.values()), entry["split_counts"]["train"])
        self.assertEqual(sum(training.values()), entry["training_qc"]["decoded"])
        self.assertEqual(sum(v for k,v in training.items() if k.startswith("Brinjal_")), 101)
        for name in ("khetleaf", "kokrajhar-tomato"):
            row = next(r for r in rows if r["id"] == name)
            self.assertFalse(row["training_ready"] or row["independent_ready"] or row["allowed_roles"])
            self.assertEqual(row["verified_independent_groups"], 0)
