"""Closed Sikkim demo. Only synthetic fixtures here, no training cache or downloads."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image
from streamlit.testing.v1 import AppTest

import guardian_crop as crop
from training import prepare_sikkim_examples as prep


def make_fixture(root):
    records = []
    labels = list(crop.LABELS)
    for i in range(3):
        stream = BytesIO()
        Image.new("RGB",(300,300),(i*50,100,200)).save(stream,format="JPEG")
        raw = stream.getvalue()
        key = sha256(raw).hexdigest()
        (root/(key+".jpg")).write_bytes(raw)
        records.append(dict(key=key, folder=labels[i], neighbor=[2,2,1][i], group=[0,0,2][i]))
    vectors = np.zeros((3, crop.DIMENSIONS),dtype="<f4")
    vectors[:,:2] = [(1,0),(1,.1),(0,1)]
    raw = vectors.tobytes()
    (root/"features.bin").write_bytes(sha256(raw).digest()+raw)
    index = json.dumps(dict(examples=records)).encode()
    (root/"index.json").write_bytes(index)
    return sha256(index).hexdigest()


class SikkimExamples(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.enterContext(patch.object(crop, "ROOT", self.root))
        self.enterContext(patch.object(crop, "INDEX_SHA256", make_fixture(self.root)))

    def test_live_comparison_masks_related_examples_and_checks_identity(self):
        rows = crop.catalogue()
        photo = crop.image_bytes(rows[0])
        self.assertEqual(crop.match(rows, photo), 0)
        self.assertIsNone(crop.match(rows, photo+b"changed"))
        self.assertEqual(crop.predict(rows, 0), rows[2])
        self.assertEqual(crop.predict(rows, 2), rows[1])
        with self.assertRaises(ValueError):
            crop.nearest([[1,1],[1,1]], [1,1])
        for vector in ([0,0],[np.nan,1],[np.inf,0]):
            with self.assertRaises(ValueError):
                crop.nearest([[1,0],vector], [0,1])

    def test_corrupt_or_changed_package_cannot_supply_labels(self):
        rows = crop.catalogue()
        (self.root/(rows[0].key+".jpg")).write_bytes(b"bad")
        with self.assertRaises(ValueError):
            crop.image_bytes(rows[0])
        (self.root/"features.bin").write_bytes(b"bad")
        with self.assertRaises(ValueError):
            crop.predict(rows, 0)
        (self.root/"index.json").write_bytes(b"{}")
        self.assertFalse(crop.catalogue())

    def test_builder_preserves_existing_data_and_requires_verified_archive(self):
        path = self.root/"fixture"
        prep.save_once(path, b"existing")
        prep.save_once(path, b"existing")
        with self.assertRaises(ValueError):
            prep.save_once(path, b"replacement")
        self.assertEqual(path.read_bytes(), b"existing")
        with patch.object(prep,"verify_local",side_effect=ValueError("archive")), \
                patch.object(prep,"extract") as extract, self.assertRaisesRegex(ValueError,"archive"):
            prep.prepare()
        extract.assert_not_called()

    def test_examples_uploads_and_camera_are_isolated(self):
        rows = crop.catalogue()
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1]/"Main.py"), default_timeout=60)
        app.session_state.page = "crop"
        def check():
            next(b for b in app.button if b.label=="Check image").click().run()
            self.assertFalse(app.exception)
        with patch("socket.socket.connect", side_effect=AssertionError("No network")):
            app.run()
            app.radio[0].set_value("Dataset examples").run()
            check()
            self.assertTrue(any("Labels differ" in c.value for c in app.caption))
            self.assertTrue(any(rows[2].label in x.value for x in app.markdown))
            app.selectbox[0].select_index(1).run()
            self.assertNotIn("check",app.session_state)
            app.radio[0].set_value("Upload image").run()
            photo = crop.image_bytes(rows[0])
            app.get("file_uploader")[0].upload("unrelated.jpg",photo,"image/jpeg").run()
            check()
            self.assertTrue(any("Published label" in x.value for x in app.markdown))
            app.get("file_uploader")[0].upload("healthy.jpg",photo+b"edited","image/jpeg").run()
            check()
            self.assertTrue(any("No exact dataset match" in i.value for i in app.info))
            self.assertFalse(any("Published label" in x.value for x in app.markdown))
            app.radio[0].set_value("Camera").run()
            self.assertNotIn("check",app.session_state)
            app.button(key="nav_skin").click().run()
            self.assertNotIn("Dataset examples",app.radio[0].options)
            self.assertFalse(app.exception)
