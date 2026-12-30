"""Synthetic site allocation cases for a sparse Indian tomato catalogue."""
from collections import Counter
import unittest

from test_india_jobs import groups, digest, pin
from training.india_crop import matched_arms, field_overlap
from training.india_partition import approved_partition, propose
from training.india_policy import audit, DEVELOPMENT


def sparse(trial=0, field_farms=6):
    """Disease-specific sites, two controlled sites and no shared shoots."""
    cfg = groups("crop")
    raw = cfg["originals"]
    cfg["originals"] = []
    for index, label in enumerate(cfg["labels"]):
        for j in range(field_farms + (2 if label != "__unknown__" else 0)):
            tag = f"source-{trial}-{index}-{j}"
            item = dict(raw[index], source="sample" if j < field_farms else "paper",
                        sha256=digest(tag), pixels=digest("pixels"+tag),
                        dhash=digest("dhash"+tag)[:16])
            for key in ("farm", "plant", "session", "parent"):
                suffix = f"control-{j}" if key == "farm" and j >= field_farms else tag
                item[key] = digest(key+suffix)
            cfg["originals"].append(item)
    return cfg


def assignment(plan):
    return {r["farm"]:r["split"] for r in plan["rows"]}


class CropPartition(unittest.TestCase):
    def test_sparse_sites_meet_all_roles_without_touching_reserve(self):
        cfg = sparse()
        plan = propose(**cfg)
        with self.assertRaisesRegex(ValueError, "pin"):
            approved_partition(cfg)
        cfg["originals"].reverse()
        self.assertEqual(plan, propose(**cfg))
        with pin(plan):
            self.assertEqual(plan, approved_partition(cfg))
            self.assertEqual(set(matched_arms(plan)), {"controlled", "mixed", "field"})
        counts = Counter()
        for row in plan["rows"]:
            if row["source"] == "paper":
                self.assertEqual(row["split"], "train")
            elif row["split"] == "locked":
                self.assertEqual(row, dict(cfg["reserve"][0], split="locked"))
            else:
                counts[row["split"],row["label"]] += 1
        self.assertEqual(counts, Counter({(s,n):2 for s in DEVELOPMENT for n in cfg["labels"]}))

    def test_repeated_views_never_make_a_new_site_or_shift_split(self):
        cfg = sparse(13, 8)
        before = assignment(propose(**cfg))
        first = cfg["originals"][0]
        for i in range(18):
            tag = "view-" + str(i)
            cfg["originals"].append(dict(first, sha256=digest(tag), dhash=digest("hash"+tag)[:16],
                                         pixels=digest("p"+tag), parent=digest("a"+tag)))
        plan = propose(**cfg)
        self.assertEqual(assignment(plan), before)
        with pin(plan):
            matched_arms(plan)
        with self.assertRaisesRegex(ValueError, "field farms"):
            propose(**sparse(field_farms=5))

    def test_forced_sites_and_cross_farm_neighbours(self):
        cfg = sparse(8, 7)
        left, right = cfg["originals"][:2]
        right["dhash"] = f'{int(left["dhash"], 16)^1:016x}'
        plan = propose(**cfg)
        roles = assignment(plan)
        self.assertEqual(roles[left["farm"]], roles[right["farm"]])
        with pin(plan):
            audit(plan)
        for index in range(4):
            # A field farm also supplying a controlled picture stays in training.
            control = next(r for r in cfg["originals"] if r["source"]=="paper")
            cfg["originals"].append(dict(control, sha256=digest("c"+str(index)),
                pixels=digest("cp"+str(index)), dhash=digest("ch"+str(index))[:16],
                farm=cfg["originals"][index]["farm"], session=digest("cs"+str(index)),
                plant=digest("pl"+str(index)), parent=digest("pa"+str(index))))
        with self.assertRaisesRegex(ValueError, "field farms"):
            propose(**cfg)

    def test_linked_farms_can_exhaust_search_without_relaxing_constraints(self):
        cfg = sparse()
        first = int(cfg["originals"][0]["dhash"], 16)
        for i in range(6):
            cfg["originals"][i]["dhash"] = f"{first^i:016x}"
        with self.assertRaisesRegex(ValueError, "search budget"):
            propose(**cfg, trials=2)

    def test_single_label_farms_are_visible_despite_a_balanced_split(self):
        plan = propose(**sparse())
        with self.assertRaisesRegex(ValueError, "pin"):
            field_overlap(plan)
        with pin(plan):
            result = field_overlap(plan)
        self.assertEqual(result["label_order"], plan["labels"])
        self.assertEqual(set(result["roles"]), set(DEVELOPMENT))
        for levels in result["roles"].values():
            self.assertEqual(levels["farm"]["single_label"], 8)
            self.assertEqual(levels["farm"]["shared"][0], [2, 0, 0, 0])
            self.assertEqual(levels["state"]["shared"][0], [1, 1, 1, 1])
        other = propose(**groups("crop"))
        with pin(other):
            for levels in field_overlap(other)["roles"].values():
                farm = levels["farm"]
                self.assertEqual(farm["single_label"], 0)
                self.assertEqual(farm["shared"][0], [farm["total"]]*4)
