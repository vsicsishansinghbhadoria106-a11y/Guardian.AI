from io import BytesIO
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from test_crop_report import local, photo


def fixture(n):
    out = BytesIO()
    photo(n).image.save(out,"PNG")
    return out.getvalue()


class CropPageTests(TestCase):
    def test_local_report_reset_and_no_repeated_calls(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1]/"Main.py"),default_timeout=60)
        app.session_state.page="crop"
        def click(label):
            next(b for b in app.button if b.label==label).click().run()
            self.assertFalse(app.exception)
        with patch("crop_scan.vision.engine") as engine, patch("crop_scan.provider.analyze") as cloud:
            predict = engine.return_value
            predict.return_value = local()
            app.run()
            app.get("file_uploader")[0].upload("irrelevant.png",fixture(1),"image/png").run()
            click("Add another photo")
            app.get("file_uploader")[1].upload("wronglabel.png",fixture(2),"image/png").run()
            click("Analyse Crop")
            app.run()
            self.assertEqual(predict.call_count,2)
            cloud.assert_not_called()
            self.assertEqual(app.session_state.crop_outcome.report.crop,"tomato")
            click("Ask Guardian")
            app.chat_input[0].set_value("What disease is affecting my crop?").run()
            self.assertIn("tomato",app.session_state.history[-1][1])
            click("Revise crop assessment")
            app.get("file_uploader")[0].upload("third.png",fixture(3),"image/png").run()
            self.assertNotIn("crop_context",app.session_state)
            self.assertNotIn("crop_pdf",app.session_state)
            self.assertNotIn("crop_outcome",app.session_state)
