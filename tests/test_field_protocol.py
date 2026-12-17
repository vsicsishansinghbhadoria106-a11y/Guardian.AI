import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from training.field_protocol import final_test, membership, lesson, education
from training.cohorts import LABELS


class Protocol(unittest.TestCase):
    def test_membership(self):
        a = dict(source="plantdoc", group="g1", label="early_blight", domain="tomato",
                 category="field", split="development")
        b = dict(a, group="g2")
        self.assertEqual(membership([a,b]), membership([b,a]))
        for key in a:
            self.assertNotEqual(membership([a,b]), membership([dict(a, **{key: "new"}),b]))

    def test_holdout_guard(self):
        with tempfile.TemporaryDirectory() as d, patch("training.field_protocol.validate"), \
             patch("training.field_protocol.verify", return_value={"recipe": "mixed", "split_sha256": "dev",
                                                                 "model_sha256": "digest"}), \
             patch("training.field_protocol.reserve", return_value=[]), \
             patch("training.field_protocol.independent_once") as evaluate:
            save = Path(d)
            with self.assertRaisesRegex(ValueError, "Reserved"):
                final_test(Path("dev"), Path("candidate"), save)
            (save/"independent-started.json").touch()
            with self.assertRaisesRegex(ValueError, "already started"):
                final_test(Path("dev"), Path("candidate"), save)
            evaluate.assert_not_called()

    def test_lessons_never_disclose_matches(self):
        for label in LABELS:
            self.assertNotIn(label, lesson("accepted"))
        self.assertEqual(lesson("future"), lesson(None))
        self.assertEqual(education({"reasons": {"quality":3}})[0]["examples"], 3)
