from email.message import Message
from io import BytesIO
import json
import unittest
from unittest.mock import patch

from training.india_code_versions import compare, read_listing


def release(version, sizes):
    files = [dict(size=n, computed_md5=f"{i:032x}", supplied_md5=f"{i:032x}",
                  download_url="https://example.invalid/forbidden", name="private")
             for i, n in enumerate(sizes)]
    return dict(doi=f"10.6084/m9.figshare.30550889.v{version}", version=version, files=files,
                is_embargoed=False, license={"url": None})


class OralVersions(unittest.TestCase):
    def test_no_patient_inference_or_network_from_release_listings(self):
        a, b = release(4, [4, 6]), release(5, [4, 6, 8])
        with patch("training.india_code_versions.build_opener") as opener:
            result = compare(a, b)
            opener.assert_not_called()
        self.assertEqual(result["matching_files"], 2)
        self.assertEqual(result["matching_bytes"], 10)
        self.assertEqual(result["additional_v5_bytes"], 8)
        self.assertEqual(result["missing_licence_fields"], 2)
        self.assertFalse(result["patient_overlap_known"] or result["independent_authorized"]
                         or result["clinical_access_authorized"])
        for value in ("private", "https", a["files"][0]["computed_md5"]):
            self.assertNotIn(value, json.dumps(result))

    def test_only_bounded_json_from_the_catalogue_endpoint(self):
        for content_type in ("application/json", "application/zip"):
            response = BytesIO(b'{"version":5}')
            response.headers = Message()
            response.headers["Content-Type"] = content_type + "; charset=utf-8"
            response.status = 200
            with patch("training.india_code_versions.build_opener") as opener:
                opener.return_value.open.return_value = response
                if content_type == "application/json":
                    self.assertEqual(read_listing(5), {"version": 5})
                else:
                    with self.assertRaises(ValueError):
                        read_listing(5)
                opener.return_value.open.assert_called_once_with(
                    "https://api.figshare.com/v2/articles/30550889/versions/5", timeout=35)

    def test_different_packages_do_not_prove_independence(self):
        a, b = release(4, [6]), release(5, [6])
        b["files"][0].update(computed_md5="f"*32, supplied_md5="f"*32)
        result = compare(a, b)
        self.assertEqual(result["matching_files"], 0)
        self.assertFalse(result["independent_authorized"] or result["patient_overlap_known"])

    def test_unreviewed_metadata_and_inconsistent_sizes_fail(self):
        a, b = release(4, [4]), release(5, [4])
        for change in (dict(files=[]), dict(files=a["files"]*2), dict(is_embargoed=True),
                       dict(version=5), dict(doi="another")):
            with self.assertRaises(ValueError):
                compare(dict(a, **change), b)
        for change in (dict(size=7), dict(size=True), dict(supplied_md5="f"*32), dict(is_link_only=True)):
            with self.assertRaises(ValueError):
                compare(dict(a, files=[dict(a["files"][0], **change)]), b)
        with patch("training.india_code_versions.build_opener") as opener:
            with self.assertRaises(ValueError):
                read_listing("5/files")
            opener.assert_not_called()
