from copy import deepcopy
import unittest

from training import assam_reserve as reserve


class ReserveTests(unittest.TestCase):
    def setUp(self):
        self.files = [reserve.CSV]
        self.rows = [["Image_path", "Class", "label", "PlantID", *map(str, range(81)), "Date"]]
        self.expected = {}
        for code, label in reserve.CODES.items():
            name = "fake_" + code
            self.rows.append([label + "/" + name + "_crop.jpg", label, code, name,
                              *(["0"] * 81), "24022026" if code == "2" else "18022026"])
            self.files += [f"image_root/{label}/{name}_crop.jpg", f"masks/{label}_masks/{name}_crop.png"]
            self.expected[label] = 1

    def check(self):
        data = "\n".join(",".join(row) for row in self.rows).encode()
        return reserve.inventory(data, self.files, self.expected)

    def test_anonymous_date_warning_and_no_outcomes(self):
        report = self.check()
        self.assertEqual(report["ids"], 4)
        self.assertEqual(report["outside_published_dates"], 1)
        self.assertEqual(report["status"], "quarantined")
        self.assertNotIn("fake_", str(report))

    def test_no_duplicate_missing_or_relabelled_members(self):
        for col, value in ((0, "../x.jpg"), (1, "healthy"), (2, "1"), (3, "fake_1"), (-1, "bad")):
            old = self.rows[1][col]
            self.rows[1][col] = value
            with self.assertRaises(ValueError):
                self.check()
            self.rows[1][col] = old
        self.files.append(self.files[1])
        with self.assertRaises(ValueError):
            self.check()
        self.files = self.files[:-2]
        with self.assertRaises(ValueError):
            self.check()

    def test_closed_or_changed_source(self):
        url = reserve.RECORD + "/files/" + reserve.NAME + "/content"
        data = dict(metadata=dict(access_right="open", license=dict(id="cc-by-4.0")),
                    files=[dict(key=reserve.NAME, size=reserve.SIZE, checksum="md5:" + reserve.MD5,
                                links={"self":url})])
        self.assertEqual(reserve.verify_record(data), url)
        modified = deepcopy(data)
        modified["files"][0]["checksum"] = "changed"
        with self.assertRaises(ValueError):
            reserve.verify_record(modified)
        data["metadata"]["license"]["id"] = "other"
        with self.assertRaises(ValueError):
            reserve.verify_record(data)
        with self.assertRaises(ValueError):
            reserve.index_check(b"partial")
