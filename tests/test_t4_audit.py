import unittest
from training.t4_audit import check_external, FLAT, GATED, LABELS


class ColabEvidence(unittest.TestCase):
    def test_report_matches_cells_and_totals(self):
        def row(matrix, correct, total, rejected, bad):
            return dict(labels=list(LABELS), confusion=matrix, macro_f1=.23934018051,
                        accepted_accuracy=dict(count=correct, total=total),
                        false_rejection=dict(count=rejected, total=72),
                        false_acceptance=dict(count=bad, total=24))
        report = dict(external=dict(flat=row(FLAT, 13, 40, 41, 9),
                                    hierarchical=row(GATED, 1, 13, 62, 3)),
                      unrelated=dict(flat=dict(false_acceptance=dict(count=0, total=142))))
        check_external(report)
        report["external"]["flat"]["false_rejection"]["count"] += 1
        with self.assertRaises(ValueError):
            check_external(report)
