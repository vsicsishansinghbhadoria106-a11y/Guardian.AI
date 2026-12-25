from hashlib import sha256
import unittest

from training.farm_audit import audit, DEVELOPMENT, IDENTITIES, LABELS


def token(value):
    return sha256(value.encode()).hexdigest()


class FarmAudit(unittest.TestCase):
    def setUp(self):
        self.sources = {s: {"scope": role, "rights": token(s)}
                        for s, role in [("a", "development"), ("b", "locked")]}
        self.rows = []
        for i, split in enumerate((*DEVELOPMENT, "locked")):
            for j, label in enumerate(LABELS):
                key = f"frame-{i}-{j}"
                row = dict(split=split, region="south" if i == 3 else "north",
                           source="b" if i == 3 else "a", farm=f"farm-{i}", plant=key,
                           session=f"trip-{i}", parent=key, review=token("review"+key),
                           sha256=token(key), pixels=token("rgb"+key), dhash=token("gray"+key)[:16])
                if i != 3:
                    row["label"] = label
                self.rows.append(row)

    def test_locked_counts_only_and_reproducible_digest(self):
        report = audit(self.sources, self.rows)
        self.assertEqual(report, audit(self.sources, self.rows[::-1]))
        self.assertEqual(report["locked_count"], 4)
        self.assertNotIn("locked", report["development_counts"])
        self.assertNotIn("frame-", str(report))
        with self.assertRaisesRegex(ValueError, "exposed"):
            audit(self.sources, [*self.rows[:-1], dict(self.rows[-1], label="healthy")])

    def test_farms_plants_sessions_and_held_region(self):
        for key in (*IDENTITIES, "region", "source", "sha256", "pixels"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                audit(self.sources, [*self.rows[:-1], dict(self.rows[-1], **{key:self.rows[0][key]})])
        self.rows[5]["farm"] = self.rows[1]["farm"]
        with self.assertRaisesRegex(ValueError, "farm"):
            audit(self.sources, self.rows)

    def test_near_duplicates_and_disagreement(self):
        self.rows[-1]["dhash"] = f"{int(self.rows[0]['dhash'], 16) ^ 15:016x}"
        with self.assertRaisesRegex(ValueError, "Near duplicates"):
            audit(self.sources, self.rows)
        self.rows[1]["parent"] = self.rows[0]["parent"]
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            audit(self.sources, self.rows[:-1])

    def test_no_guessing_missing_provenance_or_classes(self):
        for change in (dict(farm="unknown"), dict(review=""), dict(label="blight"),
                       dict(dhash="-1"), dict(source="waykule"), dict(split="external")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                audit(self.sources, [dict(self.rows[0], **change), *self.rows[1:]])
        for bad in (self.rows[1:], self.rows[:-4]):
            with self.assertRaises(ValueError):
                audit(self.sources, bad)
        self.sources["a"]["rights"] = "public"
        with self.assertRaisesRegex(ValueError, "rights"):
            audit(self.sources, self.rows)
