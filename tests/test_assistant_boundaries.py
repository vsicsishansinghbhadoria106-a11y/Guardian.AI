import unittest
from unittest.mock import patch

from guardian_assistant import BITE_HELP, EMERGENCY, TOPICS, UNSUPPORTED, offline_chat_reply as reply


class AssistantBoundaries(unittest.TestCase):
    def test_specific_and_unspecified_bites(self):
        for lang, prompt in (("en", "I was bitten"), ("en", "dog bit me"), ("hi", "कुत्ते ने मुझे काटा"),
                             ("hinglish", "kutte ne kaata hai")):
            self.assertEqual(reply(prompt), BITE_HELP[lang])
        urgent = [("assistant", reply("a snake bit me"))]
        self.assertEqual(reply("treatment", history=urgent), EMERGENCY["en"])
        self.assertEqual(reply("a dog bit me", history=urgent), BITE_HELP["en"])
        self.assertEqual(reply("more about football", history=urgent), UNSUPPORTED["en"])
        self.assertEqual(reply("bit by a snake", ("skin", "sample")), EMERGENCY["en"])
        self.assertEqual(reply("a bit more"), UNSUPPORTED["en"])

    def test_storage_and_offline(self):
        with patch("socket.socket", side_effect=AssertionError("Network attempted")):
            self.assertEqual(reply("photo kaise save hoti hai"), TOPICS["privacy"]["hinglish"][0])
            self.assertEqual(reply("how do I clear chat"), TOPICS["privacy"]["en"][1])
            self.assertEqual(reply("चैट हटाना है"), TOPICS["privacy"]["hi"][1])
            self.assertEqual(reply("what works offline"), TOPICS["offline"]["en"][0])
            self.assertEqual(reply("bina internet chalega"), TOPICS["offline"]["hinglish"][0])
            prior = [("assistant", reply("offline?"))]
            self.assertEqual(reply("और बताओ", history=prior), TOPICS["offline"]["hi"][1])
            self.assertEqual(reply("cloud quota"), TOPICS["offline"]["en"][1])
