from io import BytesIO
from pathlib import PurePosixPath
import unittest

from PIL import Image

from training.india_icvdd_audit import inspect, members, normalize


def jpeg(color):
    out = BytesIO()
    Image.new("RGB", (256,256),color).save(out, format="JPEG")
    return out.getvalue()


class ArchiveAudit(unittest.TestCase):
    def test_directory_fails_closed(self):
        prefix = "-rw-r--r-- 0 0 0 230 Apr 30 2025 "
        valid = prefix+"ICVDD_v1/Tomato_Healthy/001.jpg"
        self.assertEqual(members([valid])[0][1],230)
        for bad in (valid, prefix+"../foreign.jpg", prefix+"C:/test.jpg", prefix+"ICVDD_v1/../bad.jpg",
                    valid.replace("230 ","999999999 "), valid.replace(".jpg",".py"), "l"+valid[1:]):
            with self.assertRaises(ValueError):
                members([valid,bad])

    def test_duplicates_and_folder_spelling_are_counted(self):
        self.assertEqual(normalize("Okra_Cercospora leaf spot"), normalize("Okra_Cercospora_leaf_spot"))
        self.assertNotEqual(normalize("Tomato_Septiria leaf spot"), normalize("Tomato_Septoria_leaf_spot"))
        fruit, other = jpeg("green"), jpeg("black")
        rows = [(PurePosixPath("ICVDD_v1/Tomato_Septiria leaf spot/a.jpg"),len(fruit)),
                (PurePosixPath("ICVDD_v1/Okra_Healthy/b.jpg"),len(other)),
                (PurePosixPath("ICVDD_v1/Okra_Healthy/b - Copy.jpg"),len(other))]
        labels = {"a.jpg":"Tomato_Septoria_leaf_spot","b.jpg":"Okra_Healthy"}
        report = inspect(BytesIO(fruit+other+other),rows,labels)
        self.assertEqual(report["matching_csv"],2)
        self.assertEqual(report["extras"],{"Okra_Healthy":1})
        self.assertEqual(report["duplicate_sets"],1)
        self.assertEqual(report["distinct_file_hashes"],2)
        self.assertEqual(report["decoded"],1)
        self.assertEqual(sum(report["discrepancies"].values()),1)
        self.assertEqual(report["duplicate_sets_with_catalogued_member"],1)
        for raw in (fruit+other, fruit+other+other+b"x", b"x"*len(fruit)+other*2):
            with self.assertRaises(ValueError):
                inspect(BytesIO(raw),rows,labels)
