import unittest
import numpy as np

from training.source_probe import LABELS, match, project, summarize_pixels


class SourceProbe(unittest.TestCase):
    def test_regions_are_disjoint(self):
        x = np.zeros((160,160,3))
        x[32:128,32:128,:] = 51
        x[:16,:] = 9
        x[20:24,16:-16] = 76
        features = summarize_pixels(x)
        np.testing.assert_allclose(features[1], [51,51,51,0,0,0])
        np.testing.assert_allclose(features[0,:3], [2.5]*3)
        with self.assertRaises(ValueError):
            summarize_pixels(x[:64])

    def test_projection_does_not_fit_to_evaluation(self):
        train = np.array([[np.zeros(6), np.ones(6)]]*4)
        self.assertEqual(project(train,train)["balanced_accuracy"], 1.)
        self.assertEqual(project(train,train[:,::-1])["balanced_accuracy"], 0.)
        self.assertEqual(project(train,train+20)["balanced_accuracy"], .5)
        with self.assertRaises(ValueError):
            project(train*0, train)

    def test_source_and_role_guard(self):
        def rows(source):
            return [dict(source=source, label=label, sha256=source+label,
                         group=source+label, split="train") for label in LABELS]
        controls, field = rows("pv"), rows("slif")
        self.assertEqual(len(match(controls,field,LABELS[:-1])),3)
        with self.assertRaises(ValueError):
            match(controls, field, LABELS)
        field[0]["split"] = "locked"
        with self.assertRaises(ValueError):
            match(controls,field,LABELS[:-1])
        with self.assertRaises(ValueError):
            match(controls,rows("assam"),LABELS[:-1])
