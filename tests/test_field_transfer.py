import unittest

import numpy as np

from training.field_transfer import LABELS, mask_border, plan, selection, selective


class FieldTransfer(unittest.TestCase):
    def setUp(self):
        self.rows = []
        for label in LABELS:
            for source in ("slif", "pv"):
                for i in range(10):
                    key = f"{source}-{i}-{label}"
                    self.rows.append(dict(label=label, split="train", source=source,
                                          group=key, path=key, sha256=key))

    def test_matched_budget_and_field_roles(self):
        a = plan(self.rows)
        self.assertEqual(a, plan(self.rows[::-1]))
        seen = set()
        for key in ("validation", "calibration"):
            self.assertEqual({r["source"] for r in a[key]}, {"slif"})
            self.assertEqual(len(a[key]), 8)
            self.assertFalse(seen.intersection(r["group"] for r in a[key]))
            seen.update(r["group"] for r in a[key])
        for key in ("field_only", "controlled_only", "mixed"):
            self.assertFalse(seen.intersection(r["group"] for r in a[key]))
            self.assertEqual(len(a[key]), 24)
        self.assertEqual(sum(r["source"] == "pv" for r in a["mixed"]), 12)

    def test_fail_closed(self):
        for invalid in (dict(source="waykule"), dict(split="locked"), dict(split="external"),
                        dict(group=self.rows[1]["group"]), dict(sha256=self.rows[1]["sha256"])):
            with self.assertRaises(ValueError):
                plan([dict(self.rows[0], **invalid), *self.rows[1:]])

    def test_no_nomination_when_all_rejected(self):
        r = [dict(label=l) for l in LABELS]
        status = ["ok"]*4
        results = selective(np.zeros((4,4)), r, 1., status)
        candidates = {k:results for k in ("mixed","controlled_only","field_only")}
        self.assertIsNone(selection(candidates)["reference"])
        candidates["mixed"] = selective(np.eye(4)*10, r, 1., status)
        self.assertEqual(selection(candidates)["reference"], "mixed")
        with self.assertRaises(ValueError):
            selection(dict(candidates, external=results))
        status[0] = "blur"
        result = selective(np.eye(4)*10, r, 1., status)
        self.assertEqual(result["false_rejection"]["count"], 1)
        self.assertEqual(result["calibrated"]["n"], 3)

    def test_occlusion_keeps_original(self):
        x = np.zeros((160,160,3))
        y = mask_border(x)
        self.assertEqual(y[0,0,0], 127)
        self.assertEqual(y[80,80,0], 0)
        self.assertFalse(x.any())
