import unittest
from unittest.mock import patch
from guardian_assistant import (EMERGENCY, LESSONS, LIMIT, UNSUPPORTED, offline_chat_reply as reply)


class ContextualTests(unittest.TestCase):
    def test_specific_subject_and_action(self):
        with patch("socket.socket", side_effect=AssertionError("network")):
            for key, en, hi, roman in (
                ("rinse", "rinse after brushing?", "ब्रश के बाद कुल्ला", "brush ke baad kulla karu"),
                ("change", "track a rash", "त्वचा का बदलाव", "daag ka badlav"),
                ("spread", "how many plants are affected", "कितने पौधों पर असर", "kitne paudhe"),
                ("distance", "can I touch a snake", "साँप के पास", "saap ko pakdu")):
                for lang, q in [("en",en),("hi",hi),("hinglish",roman)]:
                    with self.subTest(q=q):
                        result = reply(q)
                        self.assertEqual(result, LESSONS[key][lang][0])
                        self.assertEqual(reply("और बताओ", history=[("assistant",result)]),
                                         LESSONS[key]["hi"][1])

    def test_scope_and_priority(self):
        self.assertEqual(reply("skin in a game"), UNSUPPORTED["en"])
        self.assertEqual(reply("snake python code"), UNSUPPORTED["en"])
        self.assertEqual(reply("tomato price forecast"), UNSUPPORTED["en"])
        self.assertEqual(reply("rinse?"), UNSUPPORTED["en"])
        prior = [("assistant",reply("toothpaste"))]
        self.assertEqual(reply("can I rinse now",history=prior), LESSONS["rinse"]["en"][0])
        self.assertEqual(reply("why",history=[("assistant",reply("rinse after brushing"))]),
                         LESSONS["rinse"]["en"][1])
        self.assertEqual(reply("track rash treatment"), LIMIT["en"])
        self.assertEqual(reply("I was bitten",history=[("assistant",reply("hold a snake"))]),
                         EMERGENCY["en"])
        self.assertEqual(reply("cobra bite game"), EMERGENCY["en"])

    def test_bite_variants_and_ordinary_english_followups(self):
        prior = [("assistant", reply("can I touch a snake"))]
        for text in ("a bit more", "tell me a bit more", "a little bit more please"):
            with self.subTest(text=text):
                self.assertEqual(reply(text, history=prior), LESSONS["distance"]["en"][1])
                self.assertEqual(reply(text), UNSUPPORTED["en"])
        self.assertEqual(reply("what is a bit in Python?", history=prior), UNSUPPORTED["en"])
        for lang, text in (("hi", "साँप ने डँस लिया"), ("hi", "सांप ने डंसा"),
                           ("hinglish", "saap ne dass liya"), ("hinglish", "saanp ne das diya"),
                           ("en", "a python bit me"), ("en", "snake bit me a bit more than an hour ago")):
            with self.subTest(text=text):
                self.assertEqual(reply(text), EMERGENCY[lang])
        self.assertEqual(reply("it bit me", history=prior), EMERGENCY["en"])
