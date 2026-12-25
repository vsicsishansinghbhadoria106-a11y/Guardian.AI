from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from PIL import Image

from training.condition_studies import ORAL_LABELS, UNKNOWN, choose_pad, oral_choices, study_items


class ClinicalLabels(unittest.TestCase):
    def test_shard_zero_excluded_once_and_folds_locked(self):
        def sample(person, fold, label):
            return dict(patient_id=person, fold=fold, diagnostic=label, image={"bytes":b"example"})
        rows = [(0,sample("old",0,"ACK")), (1,sample("old",0,"ACK")),
                (2,sample("new",0,"NEV")), (3,sample("new",0,"BCC")),
                (7,sample("different",2,"MEL"))]
        self.assertEqual(list(choose_pad(rows)), [("test","NEV",b"example"),
                                                  ("calibration",UNKNOWN,b"example")])
        with self.assertRaises(ValueError):
            list(choose_pad(rows+[(7,sample("old",1,"BCC"))]))
        with self.assertRaises(ValueError):
            list(choose_pad([(1,sample("unknown",1,"unsupported"))]))

    def test_one_raw_view_per_patient_excludes_cancer_and_site_overlap(self):
        def name(folder, subject, site="W", kind="01. Unannotated"):
            return f"SMART-OM/{folder}/{kind}/view/ABCDE{subject:05d}_{site}_DT.jpg"
        ids = [name("01. Normal",1), name("03. OPMD",1), name("01. Normal",2),
               name("03. OPMD",2,"R"), name("04. Oral Cancer",3),
               name("03. OPMD",4,kind="03. Full annotation"), name("02. Variation from normal",5)]
        self.assertEqual(oral_choices(ids), {ids[1]:("test","opmd"),ids[-1]:("test","variation")})
        self.assertEqual(oral_choices(ids), oral_choices(ids[::-1]))

    def test_repeated_pixels_drop_the_entire_family(self):
        rng = np.random.default_rng(123)
        def rgb():
            buffer = BytesIO()
            Image.fromarray(rng.integers(0,256,(160,160,3),dtype=np.uint8)).save(buffer,format="PNG")
            return buffer.getvalue()
        base = [(s,label,rgb()) for s in ("train","validation","calibration","test")
                for label in ORAL_LABELS]
        photo = rgb()
        with TemporaryDirectory() as tmp:
            rows, drop = study_items(Path(tmp), base+[("train",UNKNOWN,photo),("test",UNKNOWN,photo)],
                                     ORAL_LABELS)
        self.assertEqual(len(rows),12)
        self.assertEqual(drop,{"similar_photos":2})
