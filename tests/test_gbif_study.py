import unittest
from training.gbif_study import records, LABELS, UNSEEN, KNOWN_NEGATIVE, ALLOWED


class SpeciesStress(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(author="Public credit", group=f"{t}:{i}", path=f"{t}-{i}.jpg",
                          license=ALLOWED[0], taxon=t)
                     for t in (*LABELS[:2], UNSEEN, KNOWN_NEGATIVE) for i in range(6)]

    def test_taxon_holdout(self):
        actual = records(self.rows)
        pools = lambda taxon: {r["pool"] for r in actual if r["group"].startswith(taxon)}
        self.assertEqual(pools(UNSEEN), {"test"})
        self.assertEqual(pools(KNOWN_NEGATIVE), {"train"})
        self.assertEqual(pools(LABELS[0]), {"test", "train"})
        self.assertEqual(len(actual), 24)

    def test_rejects_observer_overlap_and_missing_permission(self):
        for key, value in [("license", "CC BY-NC"), ("author", ""), ("group", self.rows[1]["group"])]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                records([dict(self.rows[0], **{key: value}), *self.rows[1:]])
