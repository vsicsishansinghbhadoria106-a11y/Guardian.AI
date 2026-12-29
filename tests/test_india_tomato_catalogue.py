"""Synthetic pages only. No network and no research data required."""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from training import india_tomato_catalogue as cat


def sample():
    files = {"a/a.jpg": 1, "a/b.jpg": 2, "b/b.jpg": 3, "readme.md": 4}
    spec = replace(cat.SOURCES["tnau-stages"], size=10, manifest=sha256(
        json.dumps(sorted(files.items()), separators=(",", ":")).encode()).hexdigest())
    card = dict(ref=spec.ref, id=spec.dataset_id, currentVersionNumber=spec.version,
                totalBytes=spec.size, licenseName=spec.license, isPrivate=False)
    entries = [dict(name=k, totalBytes=v) for k, v in files.items()]
    one = dict(datasetFiles=entries[:2], hasErrorMessage=False, nextPageToken="a+b",
               hasNextPageToken=True)
    two = dict(datasetFiles=entries[2:], hasErrorMessage=False, hasNextPageToken=False)
    return spec, card, one, two


class TomatoCatalogue(unittest.TestCase):
    def test_name_and_length_required(self):
        spec, card, one, two = sample()
        urls = []
        def read(endpoint):
            urls.append(endpoint)
            return [card, one, two][len(urls)-1]
        result = cat.audit(cat.listing(spec, read, lambda _: None), {("b.jpg", 2), ("a.jpg", 7)})
        self.assertIn("pageToken=a%2Bb", urls[-1])
        self.assertEqual(result["files"], 4)
        self.assertEqual(result["listed_images"], 3)
        self.assertEqual(result["matched_folders"], {"a": 1})
        self.assertEqual(result["verified_originals"], 0)
        self.assertFalse(result["training_authorized"])
        self.assertNotIn("b.jpg", json.dumps(result))

    def test_partial_check_is_explicit_and_cannot_replace_full_check(self):
        spec, card, one, two = sample()
        prefix = replace(spec, prefix_files=2, manifest=sha256(
            b'[["a/a.jpg",1],["a/b.jpg",2]]').hexdigest())
        replies = iter([card, one])
        files = cat.listing(prefix, lambda _: next(replies), lambda _: None)
        result = cat.audit(files, set(), {"another/a.jpg": 1})
        self.assertEqual(result["prior_folders"], {"a": 1})
        for target in (prefix, spec):
            replies = iter([card, dict(one, nextPageToken="", hasNextPageToken=False)])
            with self.assertRaises(ValueError):
                cat.listing(target, lambda _: next(replies), lambda _: None)

    def test_no_truncation_repeats_or_identity_drift(self):
        spec, card, one, two = sample()
        for edit in (dict(isPrivate=True), dict(currentVersionNumber=7),
                     dict(licenseName="Unknown"), dict(id=0)):
            with self.assertRaisesRegex(ValueError, "licence"):
                cat.listing(spec, lambda _: dict(card, **edit), lambda _: None)
        for edit in (dict(datasetFiles=[]), dict(datasetFiles=one["datasetFiles"]),
                     dict(hasNextPageToken=True, nextPageToken="a+b"),
                     dict(datasetFiles=[dict(name="else.jpg", totalBytes=7)]),
                     dict(hasErrorMessage=True), dict(hasNextPageToken=True)):
            replies = iter([card, one, dict(two, **edit)])
            with self.assertRaises(ValueError):
                cat.listing(spec, lambda _: next(replies), lambda _: None)
        with TemporaryDirectory() as folder:
            path = Path(folder)/"directory"
            path.write_bytes(b"incomplete")
            with self.assertRaisesRegex(ValueError, "index mismatch"):
                cat.reference(path)

    def test_inventory_tracks_manifests_and_overlaps(self):
        rows = json.loads(Path("training/india_inventory.json").read_bytes())["datasets"]
        for key, spec in cat.SOURCES.items():
            row = next(r for r in rows if r["id"] == key)
            self.assertEqual(row["manifest_sha256"], spec.manifest)
            self.assertEqual(row["listed_bytes"], spec.size)
            result = row["catalogue"]
            self.assertEqual(result["partial"], bool(spec.prefix_files))
            self.assertEqual(sum(result["prior_folders"].values()), result["prior_name_size"])
            self.assertEqual(sum(result["image_folders"].values()), result["listed_images"])
            self.assertEqual(sum(result["matched_folders"].values()), result["plantvillage_name_size"])
            for folder, count in result["matched_folders"].items():
                self.assertLessEqual(count, result["image_folders"][folder])
            self.assertFalse(result["training_authorized"] or row["independent_ready"])
            self.assertEqual(row["verified_originals"], 0)
