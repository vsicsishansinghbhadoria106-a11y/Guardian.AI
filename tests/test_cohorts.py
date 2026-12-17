import io
from pathlib import Path
from types import SimpleNamespace
import unittest
import zipfile

from training.cohorts import audit_roles
from training.field_sources import member, select_slif


class Boundaries(unittest.TestCase):
    def test_originals_only(self):
        infos = []
        for key, count in {"Healthy": 44, "Early_Blight": 60, "Late_Blight": 33,
                           "Powdery_Mildew": 12, "Bacterial_Spot": 12}.items():
            infos.extend(SimpleNamespace(filename=f"Raw_Dataset/{key}/t{i:04d}.jpg") for i in range(count))
        infos += [SimpleNamespace(filename=x) for x in ["Raw_Dataset/Late_Blight/t0558 copy.jpg",
                                                        "Phase_I-Dataset/Healthy/t0003.jpg"]]
        selected = select_slif(infos)
        self.assertEqual(len(selected), 143)
        self.assertFalse(any("copy" in x.filename or "Phase" in x.filename for x, *_ in selected))

    def test_archive_tamper(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("leaf.jpg", b"leaf")
            entry = z.infolist()[0]
        raw = buf.getvalue()
        self.assertEqual(member(raw, 0, entry), b"leaf")
        with self.assertRaises(ValueError):
            member(raw.replace(b"leafPK", b"fakePK"), 0, entry)

    def test_never_tune_on_field_test_or_related_groups(self):
        train = dict(label="healthy", domain="tomato", group="plant", source="pv", split="train", sha256="a")
        for source in ("plantdoc", "waykule", "tomato__part_1", "cucumber", "retake"):
            with self.assertRaisesRegex(ValueError, "boundary"):
                audit_roles([dict(train, source=source)])
        with self.assertRaisesRegex(ValueError, "Related"):
            audit_roles([train, dict(train, split="calibration", sha256="b")])
