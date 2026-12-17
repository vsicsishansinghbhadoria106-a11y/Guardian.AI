"""Offline, session-scoped retrieval with synthetic image checks only."""
from unittest import TestCase
from unittest.mock import patch
from guardian_assistant import BOOK, EMERGENCY, LIMIT, TOPICS, UNSUPPORTED, offline_chat_reply as reply


def history(prompt):
    return [("user", prompt), ("assistant", reply(prompt))]


class AssistantTests(TestCase):
    def test_coverage_and_no_network(self):
        self.assertEqual(BOOK["version"], 1)
        with patch("socket.socket", side_effect=AssertionError("Network attempted")):
            for key, en, hi in [("oral", "Gums?", "दाँत"), ("crop", "Leaves", "फ़सल"),
                                ("skin", "itchy skin", "त्वचा"), ("reptile", "lizard", "छिपकली"),
                                ("photo", "image check", "तस्वीर")]:
                self.assertTrue(TOPICS[key]["source"])
                self.assertEqual(reply(en), TOPICS[key]["en"][0])
                self.assertEqual(reply(hi), TOPICS[key]["hi"][0])

    def test_context_is_explicit_and_bounded(self):
        first = history("tomato leaves")
        self.assertEqual(reply("What should I do next?", history=first), TOPICS["crop"]["en"][1])
        self.assertEqual(reply("और बताओ", history=first), TOPICS["crop"]["hi"][1])
        self.assertEqual(reply("more"), UNSUPPORTED["en"])
        self.assertEqual(reply("more", history=first + history("quantum theory")), UNSUPPORTED["en"])
        self.assertEqual(reply("more about football", history=first), UNSUPPORTED["en"])
        self.assertEqual(reply("how to make tea", history=first), UNSUPPORTED["en"])
        self.assertEqual(reply("skin", history=first), TOPICS["skin"]["en"][0])
        self.assertEqual(reply("more", history=[("user", "oral")]), UNSUPPORTED["en"])

    def test_safety_precedes_photo_and_medication(self):
        context = ("reptile", "Very dark.")
        for text in ["possible snake bite", "cobra bit me check photo", "snakebite treatment"]:
            self.assertEqual(reply(text, context), EMERGENCY["en"])
        for text in ["साँप ने काट लिया", "सर्पदंश", "सांप ने काटा है फोटो"]:
            self.assertEqual(reply(text, context), EMERGENCY["hi"])
        self.assertEqual(reply("it bit me", history=history("snake")), EMERGENCY["en"])
        self.assertEqual(reply("skin medicine"), LIMIT["en"])
        self.assertEqual(reply("फसल की दवा"), LIMIT["hi"])
        self.assertEqual(reply("identify disease from image", context), LIMIT["en"])

    def test_no_substring_hits_or_ambiguous_answers(self):
        for query in ["skincareers", "check my code", "cropshare", "oralhistory", "timeline", ""]:
            self.assertEqual(reply(query), UNSUPPORTED["en"])
        self.assertIn("Which topic", reply("skin and teeth"))
        self.assertEqual(reply("आसमान नीला क्यों है"), UNSUPPORTED["hi"])

    def test_localized_photo_properties(self):
        context = ("skin", "150 × 170 pixels. Low resolution. Very dark. Low contrast.")
        text = reply("फोटो का परिणाम", context)
        for word in ("150", "अँधेरी", "छोटा", "कंट्रास्ट"):
            self.assertIn(word, text)
        self.assertNotIn("150", reply("oral care", context))
        self.assertNotIn("150", reply("result"))

    def test_followup_wiring_and_session_reset(self):
        from pathlib import Path
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "Main.py"), default_timeout=30)
        app.session_state.page = "chat"
        app.run()
        app.chat_input[0].set_value("tomato leaves").run()
        app.chat_input[0].set_value("और बताओ").run()
        self.assertEqual(app.session_state.history[-1][1], TOPICS["crop"]["hi"][1])
        next(b for b in app.button if b.label == "Clear chat").click().run()
        app.chat_input[0].set_value("more").run()
        self.assertEqual(app.session_state.history[-1][1], UNSUPPORTED["en"])
        self.assertFalse(app.exception)
