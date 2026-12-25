import unittest
from copy import deepcopy
from training.decision_review import analyze, review, PAD, PAD_LABELS, ORAL_LABELS


class DecisionTests(unittest.TestCase):
    def test_targeted_withholding_and_false_acceptance(self):
        result = analyze("oral", list(ORAL_LABELS),
                         [[3,1,0],[1,1,2],[2,0,2]], [[2,0,2],[0,0,4],[1,0,3]])
        self.assertEqual(result["correct_withheld"],2)
        self.assertEqual(result["additional_rejections"],5)
        self.assertEqual(result["accepted_accuracy"]["rate"],2/3)
        self.assertEqual(result["unsupported_acceptance"]["rate"],.25)
        self.assertEqual(result["false_rejection"]["rate"],.75)

    def test_invalid_labels_counts_or_decision_paths(self):
        raw = [[3,0,1],[0,2,2],[1,2,1]]
        for row in ([0,1,3], [3,0,2], [3,True,0], [3.0,0,1], [5,-1,0]):
            with self.assertRaises(ValueError):
                analyze("oral",list(ORAL_LABELS),raw,[row]+raw[1:])
        with self.assertRaises(ValueError):
            analyze("oral",list(ORAL_LABELS)[::-1],raw,raw)
        with self.assertRaises(ValueError):
            analyze("skin",list(PAD_LABELS),raw,raw)

    def test_skin_aggregate_totals_and_abstention(self):
        counts = {role:dict(zip(PAD_LABELS,values)) for role,values in PAD.items()}
        rows = [[0,0,0,0,n] for n in PAD["test"]]
        t = dict(labels=list(PAD_LABELS), raw=dict(confusion=rows), after_rejection=dict(confusion=rows),
                 coverage=0., known_coverage=0., unknown_false_acceptance=0., uncertain_count=0)
        ev = dict(locked_test=t, parity_sample_count=5, parity_reference="keras",
                  parity_max_abs=1e-6, independent_review="pending", unknown_review="pending")
        report = dict(counts=counts, exclusions={}, evaluation=ev)
        result = review("skin",report)
        self.assertIsNone(result["accepted_accuracy"]["rate"])
        self.assertEqual(result["supported_macro_f1"],0.)
        self.assertEqual(result["supported_coverage"]["total"],196)
        for k,v in (("external",{}),("parity_max_abs",float("nan")),("parity_sample_count",3)):
            with self.assertRaises(ValueError):
                review("skin",dict(report,evaluation=dict(ev, **{k:v})))
        for k in ("coverage","uncertain_count","known_coverage","unknown_false_acceptance"):
            with self.assertRaises(ValueError):
                review("skin",dict(report,evaluation=dict(ev, locked_test=dict(t, **{k:1}))))
        changed = deepcopy(report)
        changed["counts"]["train"]["ACK"] -= 1
        with self.assertRaises(ValueError):
            review("skin",changed)
        changed["exclusions"]["invalid_dimensions"] = 1
        review("skin",changed)
        changed["counts"]["calibration"]["ACK"] += 1
        with self.assertRaises(ValueError):
            review("skin",changed)
