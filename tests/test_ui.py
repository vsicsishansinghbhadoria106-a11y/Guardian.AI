"""Synthetic photos only. No credentials, model loads or network required."""
from io import BytesIO
from pathlib import Path
import unittest
from xml.etree import ElementTree

from PIL import Image
from streamlit.testing.v1 import AppTest

from guardian_local import image_check, offline_chat_reply, preview

ROOT = Path(__file__).resolve().parents[1]


def photo():
    buf = BytesIO()
    Image.new("RGB", (400, 300), "black").save(buf, format="PNG")
    return buf.getvalue()


class LocalTests(unittest.TestCase):
    def test_preview(self):
        image, dims = preview(BytesIO(photo()))
        self.assertEqual(dims, (400, 300))
        self.assertIn("Very dark", image_check(image, dims))
        self.assertIn("Very bright", image_check(Image.new("RGB", (100, 100), "white"), (100, 100)))
        with self.assertRaises(OSError):
            preview(BytesIO(b"invalid file"))

    def test_no_recommendation_outside_coverage(self):
        self.assertIn("outside", offline_chat_reply("quantum theory"))

    def test_assets(self):
        for name in ("mark.svg", "instrument.svg"):
            ElementTree.parse(ROOT / "ui" / name)
        for path in [ROOT / "Main.py", *list((ROOT / "ui").glob("*.*"))]:
            text = path.read_text(encoding="utf8").lower()
            for banned in ["fonts.googleapis", "super" + "hero.gif", "the " + "boys", "time.sleep", "st.secrets"]:
                self.assertNotIn(banned, text)


class NavigationTests(unittest.TestCase):
    def app(self, page):
        app = AppTest.from_file(str(ROOT / "Main.py"), default_timeout=25)
        app.session_state.page = page
        app.run()
        self.assertFalse(app.exception)
        return app

    def test_home(self):
        app = self.app("home")
        self.assertTrue(app.session_state.seen_intro)
        app.run()
        self.assertFalse(app.exception)

    def test_scanners(self):
        for page in ("oral", "skin", "crop", "reptile"):
            with self.subTest(page=page):
                app = self.app(page)
                app.get("file_uploader")[0].upload("sample.png", photo(), "image/png").run()
                self.assertFalse(app.exception)
                next(b for b in app.button if b.label == "Check image").click().run()
                self.assertFalse(app.exception)
                self.assertIn("Very dark", app.session_state.check[2])
                self.assertEqual(len(app.metric), 0)
                next(b for b in app.button if b.label.startswith("Discuss")).click().run()
                self.assertFalse(app.exception)
                self.assertEqual(app.session_state.page, "chat")
                self.assertEqual(app.session_state.context[0], page)

    def test_follow_up_preserves_chat_until_cleared(self):
        app = self.app("chat")
        app.chat_input[0].set_value("Tell me about crops").run()
        history = list(app.session_state.history)
        app.button(key="nav_crop").click().run()
        app.get("file_uploader")[0].upload("sample.png", photo(), "image/png").run()
        next(b for b in app.button if b.label == "Check image").click().run()
        next(b for b in app.button if b.label.startswith("Discuss")).click().run()
        self.assertEqual(app.session_state.history, history)
        app.chat_input[0].set_value("Explain the result").run()
        self.assertIn("Very dark", app.session_state.history[-1][1])
        next(b for b in app.button if b.label == "Clear chat").click().run()
        self.assertNotIn("context", app.session_state)
        self.assertFalse(app.session_state.history)
        self.assertFalse(app.exception)

    def test_source_change_discards_result(self):
        app = self.app("crop")
        app.get("file_uploader")[0].upload("sample.png", photo(), "image/png").run()
        next(b for b in app.button if b.label == "Check image").click().run()
        self.assertIn("check", app.session_state)
        app.radio[0].set_value("Camera").run()
        self.assertFalse(app.exception)
        self.assertNotIn("check", app.session_state)
        self.assertEqual(len(app.get("camera_input")), 1)

    def test_corrupt_upload(self):
        app = self.app("oral")
        app.get("file_uploader")[0].upload("fault.png", b"invalid", "image/png").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.error), 1)
        self.assertFalse(any(b.label == "Check image" for b in app.button))

    def test_icons(self):
        from ui import MODULES, icon
        for key in MODULES:
            self.assertEqual(ElementTree.fromstring(icon(key)).tag, "{http://www.w3.org/2000/svg}svg")

    def test_chat(self):
        app = self.app("chat")
        app.chat_input[0].set_value("What is an image check?").run()
        self.assertFalse(app.exception)
        self.assertIn("resolution", app.session_state.history[-1][1])
        next(b for b in app.button if b.label == "Clear chat").click().run()
        self.assertFalse(app.session_state.history)
        app.button(key="return_home").click().run()
        self.assertEqual(app.session_state.page, "modules")
        self.assertFalse(app.exception)


if __name__ == "__main__":
    unittest.main()
