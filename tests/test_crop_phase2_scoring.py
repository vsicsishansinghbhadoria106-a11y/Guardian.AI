from unittest import TestCase
from training.crop_phase2_review import grade


class ScoreTests(TestCase):
    def test_labels_and_missing_answers(self):
        for label in ("Healthy","Virus","Fungus","Alternaria","Alternaria+Leafminer","Insect attack"):
            self.assertEqual(grade(label,["early blight"],True)[1],"unscored")
        self.assertEqual(grade("Cutworms",[],True)[1],"withheld")
        self.assertEqual(grade("Leaf miner",["leaf miner"],False)[1],"mismatch")
        self.assertEqual(grade("Leaf miner",["aphids","leaf miner"],True)[1:],("mismatch","match"))
        self.assertEqual(grade("Magnesium",["magnesium deficiency"],True)[:2],("nutrient hypothesis","match"))
