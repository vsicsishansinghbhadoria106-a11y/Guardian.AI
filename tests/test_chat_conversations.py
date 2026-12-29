"""Exercise multi-turn and near-miss behavior using only local authored text."""
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from guardian_assistant import (ALERTS, CROP_LIMIT, EMERGENCY, ENTRIES, FIXED, LESSONS, LIMIT,
                                REPLIES, TOPICS, UNSUPPORTED, correct, offline_chat_reply as reply)


class ChatConversations(TestCase):
    def check_turns(self, *turns):
        history = []
        with patch("socket.socket",side_effect=AssertionError("unexpected network")):
            for query, answer in turns:
                result = reply(query, history=history[-1:])
                self.assertEqual(result,answer,query)
                history.extend([("user",query),("assistant",result)])

    def test_tomato_followups_and_language(self):
        self.check_turns(
            ("Mere tomato ke patte peele ho rahe hain, kya karu?", LESSONS["yellow"]["hinglish"][0]),
            ("Iska organic treatment kya hai?", CROP_LIMIT["hinglish"]),
            ("हिंदी में बताइए", CROP_LIMIT["hi"]),
            ("source?", "Reference — " + LESSONS["kisan"]["source"]))
        self.check_turns(
            ("Yellow tomato leaves", LESSONS["yellow"]["en"][0]),
            ("Only older ones", LESSONS["lower"]["en"][0]),
            ("और बताओ", LESSONS["lower"]["hi"][1]),
            ("How do I protect my skin outdoors in the sun?", LESSONS["sun"]["en"][0]),
            ("treatment", LIMIT["en"]))
        self.check_turns(
            ("टमाटर के पत्ते पीले हैं",LESSONS["yellow"]["hi"][0]),
            ("भूरे धब्बे",LESSONS["spots"]["hi"][0]),
            ("Hinglish please",LESSONS["spots"]["hinglish"][0]),
            ("How many fruits per tomato plant?",UNSUPPORTED["en"]),
            ("Why?",UNSUPPORTED["en"]))

    def test_all_sources_and_untrusted_history(self):
        self.assertEqual(len(REPLIES),6*len(ENTRIES)+3*len(FIXED))
        for key,entry in ENTRIES.items():
            src = entry["source"]
            self.assertTrue(src.startswith("https://") or Path(src).is_file(),key)
            for lang in ("en","hi","hinglish"):
                self.assertEqual(len(entry[lang]),2)
                for text in entry[lang]:
                    self.assertTrue(text.strip())
                    self.assertIn(src,reply("source?",history=[("assistant", text)]))
        for key, entry in ALERTS.items():
            self.assertIn("https://",reply("source?", history=[("assistant", entry["en"])]))
        for role,line in (("assistant","unrecognized"),("user",LESSONS["ulcer"]["en"][0])):
            self.assertEqual(reply("source?",history=[(role,line)]), UNSUPPORTED["en"])

    def test_typos_and_unrelated_terms(self):
        for typo, original in (("tomatto","tomato"), ("bruhsing","brushing"),
                               ("yellwo","yellow"), ("toothepaste","toothpaste"),
                               ("medcine","medicine"), ("treatmnt","treatment")):
            self.assertEqual(correct(typo),original)
        self.assertEqual(reply("tomatto leaves yellwo"),LESSONS["yellow"]["en"][0])
        self.assertEqual(reply("medcine for rash"),LIMIT["en"])
        for q in ("skin treatment costs for insurance", "diagnose my photo"):
            self.assertEqual(reply(q),LIMIT["en"])
        for q in ("how much land per tomato", "tomatto pizza", "toothpaste in a movie",
                  "send me a photo of a snake", "tomato fruits per plant", "data storage password"):
            self.assertEqual(reply(q),UNSUPPORTED["en"])

    def test_context_does_not_suppress_safety(self):
        self.check_turns(("Photo quality",TOPICS["photo"]["en"][0]),
                         ("How can I improve it?",TOPICS["photo"]["en"][1]),
                         ("I was bitten",ALERTS["animal_bite"]["en"]),
                         ("It was a snake",EMERGENCY["en"]),
                         ("Can I wait?",EMERGENCY["en"]))
        for q in ("How do I prevent snake bites?", "Avoid snake bites at night"):
            self.assertEqual(reply(q),LESSONS["avoid"]["en"][0])
        for q in ("snake bite prevent swelling", "a snake bit me at night", "snakebite prevent infection"):
            self.assertEqual(reply(q),EMERGENCY["en"])

    def test_real_session_uses_same_offline_answers(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1]/"Main.py"),default_timeout=45)
        app.session_state.page = "chat"
        app.run()
        for prompt, expected in (("Tamatar ke patte peele hain",LESSONS["yellow"]["hinglish"][0]),
                                 ("Iska organic treatment kya hai?",CROP_LIMIT["hinglish"]),
                                 ("In English", CROP_LIMIT["en"])):
            app.chat_input[0].set_value(prompt).run()
            self.assertFalse(app.exception)
            self.assertEqual(app.session_state.history[-1],("assistant", expected))
        next(b for b in app.button if b.label=="Clear chat").click().run()
        app.chat_input[0].set_value("Iska organic treatment kya hai?").run()
        self.assertEqual(app.session_state.history[-1][1],LIMIT["hinglish"])
