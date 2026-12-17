"""Research regressions using synthetic arrays only."""
import unittest
from unittest.mock import patch
import numpy as np

from guardian_ml.runtime import UNKNOWN
from training.cohorts import LABELS
from training.field_metrics import calibration_quality, interval, report, route
from training.field_eval import quality
from training.field_fit import sample
from training.progressive import targets


class Policies(unittest.TestCase):
    def test_reject_all_cannot_claim_accuracy(self):
        rec = [dict(label=k, category="fixture", quality="corrupt") for k in LABELS]
        m = report(rec, [1., 1.], True)
        self.assertIsNone(m["accepted_accuracy"]["rate"])
        self.assertEqual(m["coverage"]["rate"], 0)
        self.assertEqual(m["false_rejection"]["rate"], 1.)
        self.assertEqual(m["false_acceptance"]["rate"], 0.)
        self.assertEqual(m["macro_f1"], 0.)

    def test_independent_gate_and_flat_comparison(self):
        known = np.array([.95,.03,.01,.01])
        for domain, expected in [([.02,.03,.95],"plant_gate"), ([.01,.96,.03],"crop_gate"),
                                 ([.99,.005,.005],"accepted")]:
            self.assertEqual(route(known, domain)[1], expected)
        self.assertEqual(route(known)[0], LABELS[0])
        row = dict(label=UNKNOWN, domain=UNKNOWN, category="device", quality="ok",
                   logits=[8.,0.,0.,0.], domain_logits=[0.,0.,8.])
        self.assertEqual(report([row], [1.,1.], False)["false_acceptance"]["rate"], 1.)
        gated = report([row], [1.,1.], True)
        self.assertEqual(gated["false_acceptance"]["rate"], 0.)
        self.assertIsNone(gated["false_rejection"]["rate"])

    def test_calibration_and_quality(self):
        self.assertEqual(calibration_quality([0,1], [[.8,.2],[.2,.8]])["n"],2)
        self.assertAlmostEqual(calibration_quality([0,1], [[.8,.2],[.2,.8]])["ece10"], .2)
        self.assertIsNone(interval(0,0)["ci95"])
        self.assertGreater(interval(0,12)["ci95"][1], .2)
        x = np.linspace(1,245,160)[None,None,:,None]
        self.assertEqual(quality(np.tile(x, (1,160,1,3))), "blur")
        self.assertEqual(quality(np.zeros((1,160,160,3))), "exposure")

    def test_control_excludes_other_sources(self):
        r = [dict(label=k, source="pv") for k in LABELS] + [dict(label=UNKNOWN, source="oi")]
        a, b = sample((np.eye(5), r, 0.), "control")
        self.assertEqual(a.shape[0], 4)
        np.testing.assert_array_equal(b, np.arange(4))
        _, weights = targets(r, "label", LABELS)
        self.assertAlmostEqual(float(weights[0]), 2*float(weights[4]))
        with self.assertRaises(ValueError):
            targets(r[:2], "label", LABELS)
