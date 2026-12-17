"""Synthetic sources. Do not use clinical records or connect to a data host."""
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PIL import Image
from guardian_ml.runtime import UNKNOWN
from training.clinical_bench import select_pad, write_rgb, UnsupportedPhoto
from training.oral_views import PREFIX, VIEWS, select_views


class PublicBenchmarkTests(TestCase):
    def test_skin_grouping_exif_and_unsupported_labels(self):
        photo = BytesIO()
        exif = Image.Exif()
        exif[270] = "test only"
        Image.new("RGB", (100, 70), "gray").save(photo, "PNG", exif=exif)
        r = dict(patient_id="example", fold=0, diagnostic="ACK", image={"bytes": photo.getvalue()})
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            rows = select_pad(root, [r, r, dict(r, patient_id="another", fold=2, diagnostic="NEV")])
            self.assertEqual([row["pool"] for row in rows], ["test", "train"])
            self.assertEqual([row["label"] for row in rows], ["ACK", UNKNOWN])
            self.assertNotIn("example", str(rows))
            self.assertNotIn("another", str(rows))
            with Image.open(root / rows[0]["path"]) as out:
                self.assertFalse(out.getexif())
            for invalid in [dict(r, patient_id=""), dict(r, fold=9), dict(r, diagnostic="none")]:
                with self.assertRaises(ValueError):
                    select_pad(root, [invalid])
            with self.assertRaisesRegex(ValueError, "crosses"):
                select_pad(root, [r, dict(r, fold=1)])

    def test_pixel_limit_before_decode(self):
        with patch("training.clinical_bench.Image.open") as open_photo:
            img = open_photo.return_value.__enter__.return_value
            img.width, img.height = 5000, 4000
            with self.assertRaises(UnsupportedPhoto):
                write_rgb(Path("unused"), 0, b"", size=160)
            img.load.assert_not_called()

    def test_oral_excludes_cross_site_ambiguous_and_annotated_views(self):
        def group(i, site):
            return [f"{PREFIX}SYNTH{i:05d}_{site}_{code}.jpeg" for code in ("DT", "VT", "LA", "UL")]
        valid = [name for i in range(80) for name in group(i, "R" if i < 40 else "W")]
        invalid = (group(100, "W") + group(100, "R") + group(101, "R")[:2] +
                   [s.replace("01. Unannotated", "02. Region annotation") for s in group(102, "W")] +
                   [PREFIX + "ambiguous.jpg"])
        selected = select_views(valid + invalid)
        self.assertEqual(selected, select_views(reversed(valid)))
        self.assertEqual(len(selected), 80)
        self.assertEqual({x[0] for x in selected.values()}, set(VIEWS))
        for name, (_, pool) in selected.items():
            self.assertEqual(pool, "test" if "_W_" in name else "train")
            self.assertIn(name, valid)
