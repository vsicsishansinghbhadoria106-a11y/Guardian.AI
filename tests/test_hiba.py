import unittest
from training.hiba import MAPPING, UNKNOWN, reserve, select


class ExternalSkin(unittest.TestCase):
    def setUp(self):
        self.row = dict(image_type="clinical: overview", diagnosis="nevus", isic_id="ISIC_123",
                        patient_id="one", lesion_id="a", attribution="test", copyright_license="CC-BY")

    def test_single_clinical_view_and_subject(self):
        self.assertEqual(select([dict(self.row, image_type="dermoscopic")]), [])
        records = [self.row, dict(self.row, isic_id="ISIC_456", diagnosis="melanoma")]
        self.assertEqual(len(select(records)),1)
        self.assertEqual(select(records), select(records[::-1]))
        self.assertEqual(MAPPING["melanoma"], UNKNOWN)
        self.assertEqual(MAPPING["basal cell carcinoma"], "BCC")

    def test_unverified_inputs_stop(self):
        with self.assertRaises(ValueError):
            reserve(b"not the approved source")
        for change in (dict(copyright_license="CC-BY-NC"), dict(patient_id=""),
                       dict(diagnosis="unmapped"), dict(isic_id="../example")):
            with self.assertRaises(ValueError):
                select([dict(self.row, **change)])
        with self.assertRaises(ValueError):
            select([self.row,dict(self.row, patient_id="two",isic_id="ISIC_333")])
