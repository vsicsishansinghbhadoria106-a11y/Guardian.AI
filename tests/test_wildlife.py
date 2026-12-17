"""Synthetic GBIF records only."""
from unittest import TestCase
from training.wildlife import eligible


class WildlifeTests(TestCase):
    def record(self):
        return {"key": 1, "recordedBy": " Observer ", "species": "A b",
                "countryCode": "IN", "decimalLongitude": 0, "decimalLatitude": 0,
                "media": [{"creator": "Photographer", "license": "http://creativecommons.org/licenses/by/4.0/",
                           "identifier": "https://inaturalist-open-data.s3.amazonaws.com/photos/42/original.jpg"}]}

    def test_only_approved_media(self):
        row = self.record()
        item = eligible(row, "A b")
        self.assertEqual(set(item), {"author", "license", "url", "taxon", "gbif", "group"})
        self.assertEqual(item["author"], "Photographer")
        self.assertIsNone(eligible(row, "Other"))
        self.assertIsNone(eligible(dict(row, countryCode="XX"), "A b"))
        self.assertIsNone(eligible(dict(row, recordedBy="  "), "A b"))
        self.assertEqual(item["group"], eligible(dict(row, recordedBy="observer"), "A b")["group"])
        for rights in ["", None, "https://creativecommons.org/licenses/by-nc/4.0/"]:
            row["media"][0]["license"] = rights
            self.assertIsNone(eligible(row, "A b"))
        row["media"][0]["license"] = "https://creativecommons.org/publicdomain/zero/1.0/"
        self.assertIsNotNone(eligible(row, "A b"))
        row["media"][0]["identifier"] = "https://untrusted.invalid/photos/42/original.jpg"
        self.assertIsNone(eligible(row, "A b"))
