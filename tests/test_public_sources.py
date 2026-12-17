"""Offline integrity checks for the research-only data downloader."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from training.sources import cached, sha
from training.openimages import check_inventory, GROUPS, ROLES, CC


class SourceTests(TestCase):
    def test_changed_cache_fails_without_overwriting(self):
        with TemporaryDirectory() as tmp, patch("training.sources.fetch", return_value=b"original") as fetch:
            path = Path(tmp) / "sample"
            for _ in range(2):
                self.assertEqual(cached(path, "fixture", 100, sha(b"original")), b"original")
            fetch.assert_called_once()
            path.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                cached(path, "fixture", 100, sha(b"original"))
            self.assertEqual(path.read_bytes(), b"changed")

    def test_missing_rights_or_repeated_photographer(self):
        rows = [dict(sha256="fixture", group=str(i), license=CC, author="A", attribution="source")
                for i in range(len(GROUPS)*len(ROLES))]
        with self.assertRaises(ValueError):
            check_inventory(rows)
        with patch("training.openimages.sha", return_value="07bd49930b8579766b8786d6e144a2160c1e53b9d03d18bc2a2d3054d20accf2"):
            check_inventory(rows)
            for key, bad in [("group", "1"), ("license", "CC BY-NC"), ("attribution", "")]:
                with self.assertRaises(ValueError):
                    check_inventory([dict(rows[0], **{key: bad})] + rows[1:])
