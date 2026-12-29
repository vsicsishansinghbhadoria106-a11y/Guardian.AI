import json
import unittest

from test_india_policy import digest
from training.india_clinical_audit import KEYS, review


def entry(tag, study, role):
    return dict(domain="oral", study=study, role=role, pixels=digest("pixels"+tag),
                dhash=digest(tag)[:16], **{key:digest(key+tag) for key in KEYS})


class ClinicalLinkage(unittest.TestCase):
    def test_no_cross_domain_history_or_double_counting(self):
        past = entry("a", "history", "exposed")
        row = entry("b", "condition", "train")
        skin = dict(row, domain="skin")
        with self.assertRaisesRegex(ValueError, "separate history"):
            review([past, skin])
        with self.assertRaisesRegex(ValueError, "Repeated"):
            review([past, row, row])
        self.assertEqual(review([dict(past, domain="skin"), skin])["domain"], "skin")

    def test_identity_must_be_consistent_even_within_one_role(self):
        past = entry("a", "history", "exposed")
        row = entry("b", "condition", "train")
        for field in KEYS:
            other = dict(row, study="framing")
            other[field] = digest("different")
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "Inconsistent"):
                review([past, row, other])
        second_visit = dict(entry("c", "condition", "train"), patient=row["patient"])
        self.assertEqual(review([past, row, second_visit])["condition_participants"], "<10")

    def test_same_pixels_require_consistent_perceptual_hash_across_tasks(self):
        past = entry("history", "history", "exposed")
        row = entry("current", "condition", "train")
        with self.assertRaisesRegex(ValueError, "Inconsistent clinical pixels"):
            review([past, row, dict(row, study="framing", dhash="0"*16)])

    def test_near_copies_across_patients_within_one_role_require_review(self):
        for domain in ("oral", "skin"):
            past = dict(entry("prior", "history", "exposed"), domain=domain)
            current = dict(entry("current", "condition", "train"), dhash="0"*16, domain=domain)
            similar = dict(entry("related", "condition", "train"), dhash="0"*15+"f", domain=domain)
            bridge = dict(entry("third", "condition", "train"), dhash="0"*14+"ff", domain=domain)
            with self.subTest(domain=domain):
                with self.assertRaisesRegex(ValueError, "spans patients") as error:
                    review([past, current, similar, bridge])
                self.assertNotIn(similar["patient"], str(error.exception))
                report = review([past, current, dict(similar, patient=current["patient"])])
                self.assertEqual(report["condition_participants"], "<10")
                self.assertFalse(report["training_authorized"])

    def test_no_history_recycling_or_view_leakage(self):
        past = entry("a","history","exposed")
        proposed = entry("b","condition","locked")
        views = entry("c","framing","train")
        for key in (*KEYS,"pixels","dhash"):
            for earlier in (past, views):
                row = dict(proposed)
                row[key] = earlier[key]
                with self.subTest(key=key), self.assertRaises(ValueError):
                    review([past, views, row])
        with self.assertRaises(ValueError):
            review([past,dict(proposed, label="normal")])
        with self.assertRaises(ValueError):
            review([proposed])

    def test_same_role_linkage_and_small_cells(self):
        past = entry("a","history","exposed")
        current = entry("b","condition","train")
        framing = dict(current, study="framing")
        result = review([past,current,framing])
        self.assertEqual(result,review([framing,past,current]))
        self.assertEqual(result["linked_framing"],"<10")
        self.assertNotIn(current["patient"],json.dumps(result))
        self.assertFalse(result["training_authorized"])
        with self.assertRaises(ValueError):
            review([past,current,dict(framing, domain="skin")])
