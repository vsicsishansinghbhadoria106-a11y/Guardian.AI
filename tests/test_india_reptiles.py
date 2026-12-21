from pathlib import Path
from unittest import TestCase

from training.india_reptiles import (
    ALLOWED, KNOWN, UNSEEN, check_cohort, split_hash, pair_report, read
)


class IndiaStudy(TestCase):
    def setUp(self):
        pins = read(Path(__file__).resolve().parents[1]/"training"/"india_snapshot.json")
        self.rows = [dict(gbif=key, sha=sha, taxon=name, role=role, author=str(i), group=str(i),
                          license=ALLOWED[i%2]) for i,(key,sha,name,role) in enumerate(pins["photos"])]
        self.digest = split_hash([r["group"] for r in self.rows])

    def test_assigned_species_and_permissions(self):
        check_cohort(self.rows, self.digest)
        self.assertEqual(len(KNOWN), 6)
        self.assertEqual(sum(r["taxon"] in UNSEEN for r in self.rows), 16)
        for change in (dict(group="1"), dict(author="1"), dict(license="public"),
                       dict(sha=self.rows[1]["sha"]), dict(taxon="other")):
            with self.assertRaises(ValueError):
                check_cohort([dict(self.rows[0], **change), *self.rows[1:]], self.digest)
        with self.assertRaises(ValueError):
            check_cohort([dict(r, role="train") if r["taxon"] in UNSEEN else r
                          for r in self.rows], self.digest)

    def test_both_lookalike_directions(self):
        raw = dict(confusion=[[1,2,0,0,0,0,0], [0,1,0,0,0,0,2]])
        result = pair_report(dict(raw=raw, after_rejection=raw))
        self.assertEqual(result["raw"][KNOWN[0]]["mistaken_for_other"], 2)
        self.assertEqual(result["after_rejection"][KNOWN[1]]["other_or_rejected"], 2)
