"""Synthetic tests for the research-only similarity experiment."""
from unittest import TestCase
import numpy as np
from guardian_ml.runtime import UNKNOWN
from training.domain_study import assess, centroids, normalize, threshold


class GateTests(TestCase):
    def test_centroids_exclude_negatives_and_guard_invalid_features(self):
        vectors = np.array([[1., 0.], [0., 1.], [4., 9.]])
        np.testing.assert_allclose(centroids(vectors, np.arange(3), 2), np.eye(2))
        for bad in (np.zeros((1, 2)), np.array([[np.nan, 1.]])):
            with self.assertRaises(ValueError):
                normalize(bad)
        with self.assertRaises(ValueError):
            centroids(vectors, np.zeros(3), 2)

    def test_calibration_and_coverage(self):
        values = np.linspace(0, 1, 100)
        cutoff = threshold(values)
        self.assertGreaterEqual(np.mean(values >= cutoff), .95)
        with self.assertRaises(ValueError):
            threshold([.5] * 5)
        report = assess([("A", "A", .8), ("B", "A", .75), (UNKNOWN, "B", .9),
                         ("A", None, 1.), ("A", "A", np.nan), (UNKNOWN, "A", 0.)], cutoff)
        self.assertEqual(report, dict(known=4, known_accepted=2, correct=1, other=2,
                                      false_accepts=1, accepted=3, wrong=2))
