from copy import deepcopy
import unittest

from training.india_crop import matched_arms, _interleave
from training.india_policy import audit, GROUPS
from test_india_policy import fixture, pin, digest


def study():
    plan = fixture()
    plan["sources"]["paper"] = dict(plan["sources"]["sample"], setting="controlled", collection="paper")
    for i, row in enumerate(plan["rows"].copy()):
        if row["split"] == "locked":
            continue
        for variant in ["field", "a", "b"] if row["split"] == "train" and i < 3 else ["field"]:
            other = deepcopy(row)
            if variant != "field":
                other.update(source="paper")
            for k in (*GROUPS["crop"], "sha256", "pixels", "dhash"):
                other[k] = digest(str(i)+variant+k)[:len(row[k])]
            plan["rows"].append(other)
    return plan


class IndiaCrop(unittest.TestCase):
    def test_matched_arms_share_negatives_and_exclude_reserve(self):
        plan = study()
        with pin(plan):
            arms = matched_arms(plan)
            plan["rows"].reverse()
            self.assertEqual(arms, matched_arms(plan))
        assigned = {r["sha256"]: r for r in plan["rows"] if r["split"] == "train"}
        for arm, controlled in (("controlled",6), ("field",0), ("mixed",3)):
            self.assertEqual(len(arms[arm]), 8)
            self.assertEqual(sum(assigned[k]["source"] == "paper" for k in arms[arm]), controlled)
        common = set.intersection(*(set(keys) for keys in arms.values()))
        self.assertEqual(common, {k for k,r in assigned.items() if r["label"] == "__unknown__"})

    def test_no_single_site_or_controlled_validation(self):
        plan = study()
        plan["rows"][4]["source"] = "paper"
        with pin(plan), self.assertRaisesRegex(ValueError, "field"):
            matched_arms(plan)
        plan = study()
        for row in plan["rows"]:
            if row["split"] == "validation":
                row["farm"] = digest("only")
        with pin(plan), self.assertRaisesRegex(ValueError, "farms"):
            matched_arms(plan)

    def test_view_labels_excluded(self):
        plan = fixture("oral")
        plan["sources"]["sample"]["task"] = "anatomy"
        with pin(plan), self.assertRaisesRegex(ValueError, "Anatomical"):
            audit(plan)

    def test_one_plant_per_site_before_any_repeat(self):
        rows = [dict(farm=site, sha256=digest(site+str(i)))
                for site, n in (("one", 12), ("two", 3), ("three", 1)) for i in range(n)]
        ordered = _interleave(rows)
        self.assertEqual(ordered, _interleave(rows[::-1]))
        self.assertEqual({r["farm"] for r in ordered[:3]}, {"one","two","three"})
        self.assertEqual({r["farm"] for r in ordered[3:5]}, {"one","two"})
        self.assertEqual(len({r["sha256"] for r in ordered}), 16)

    def test_mixed_selects_distinct_sites_even_if_first_hashes_collide_on_farm(self):
        plan = study()
        rows = [r for r in plan["rows"] if r["split"] == "train" and r["label"] == "early_blight"]
        field = _interleave([r for r in rows if r["source"] == "sample"])
        paper = _interleave([r for r in rows if r["source"] == "paper"])
        paper[0]["farm"] = field[0]["farm"]
        with pin(plan):
            selected = matched_arms(plan)
        self.assertIn(field[0]["sha256"], selected["mixed"])
        self.assertIn(paper[1]["sha256"], selected["mixed"])
        self.assertNotIn(paper[0]["sha256"], selected["mixed"])
        self.assertIn(paper[0]["sha256"], selected["controlled"])

    def test_true_single_farm_still_fails(self):
        plan = study()
        for row in plan["rows"]:
            if row["split"] == "train" and row["label"] == "healthy":
                row["farm"] = digest("same")
        with pin(plan), self.assertRaisesRegex(ValueError, "Single farm"):
            matched_arms(plan)
