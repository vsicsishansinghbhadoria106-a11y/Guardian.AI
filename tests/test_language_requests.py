from unittest import TestCase
from unittest.mock import patch
from guardian_assistant import (LESSONS, TOPICS, BITE_HELP, EMERGENCY, LIMIT, UNSUPPORTED,
                                offline_chat_reply as reply)


class LanguageRequests(TestCase):
    def test_same_answer_and_level_when_switching_language(self):
        with patch("socket.socket",side_effect=AssertionError("network")):
            for key, entry in {**TOPICS, **LESSONS}.items():
                for index, original in enumerate(entry["en"]):
                    with self.subTest(topic=key, level=index):
                        history = [("assistant",original)]
                        hi = reply("हिंदी में बताइए", history=history)
                        self.assertEqual(hi,entry["hi"][index])
                        roman = reply("Hinglish mein batao",history=[("assistant",hi)])
                        self.assertEqual(roman,entry["hinglish"][index])
                        self.assertEqual(reply("English please",history=[("assistant",roman)]),original)

    def test_no_translation_of_arbitrary_content(self):
        self.assertEqual(reply("say it in Hindi"), UNSUPPORTED["hi"])
        previous = [("assistant",reply("plants"))]
        for last in [("user","plants"), ("assistant","unvetted bytes"), ("assistant",reply("weather"))]:
            self.assertEqual(reply("in English please",history=previous+[last]), UNSUPPORTED["en"])
        self.assertEqual(reply("translate my contract into Hindi",history=previous), UNSUPPORTED["hi"])

    def test_urgent_overrides_and_explicit_new_request(self):
        history = [("assistant", reply("rinse after brushing"))]
        self.assertEqual(reply("a cobra bit me in Hindi",history=history), EMERGENCY["hi"])
        self.assertEqual(reply("I was bitten. Hindi please"), BITE_HELP["hi"])
        self.assertEqual(reply("in English",history=[("assistant",EMERGENCY["hi"])]), EMERGENCY["en"])
        self.assertEqual(reply("Hinglish please",history=[("assistant",BITE_HELP["hi"])]), BITE_HELP["hinglish"])
        self.assertEqual(reply("crop photos in Hindi",history=history), TOPICS["crop"]["hi"][1])
        self.assertEqual(reply("what now in Hindi",history=[("assistant",EMERGENCY["en"])]), EMERGENCY["hi"])
        self.assertEqual(reply("why in Hindi",history=history),LESSONS["rinse"]["hi"][1])
        self.assertEqual(reply("दवा बताओ in English",history=history), LIMIT["en"])

    def test_unrelated_crop_and_food_questions(self):
        for q in ("plants per acre", "tomato soup", "tomato prices", "how many tomato seeds per hectare"):
            self.assertEqual(reply(q),UNSUPPORTED["en"])
        self.assertEqual(reply("एक एकड़ में कितने पौधे"),UNSUPPORTED["hi"])
        self.assertEqual(reply("ek acre mein kitne paudhe"),UNSUPPORTED["hinglish"])
        self.assertEqual(reply("how many plants are affected?"),LESSONS["spread"]["en"][0])
