"""No conversation state or sensitive examples outside each call."""
import unittest
from unittest.mock import patch

from guardian_assistant import TOPICS, LESSONS, LIMIT, EMERGENCY, UNSUPPORTED, offline_chat_reply as reply


class MixedTests(unittest.TestCase):
    def test_topics_and_context(self):
        with patch("socket.socket", side_effect=AssertionError("Network attempted")):
            for q, key in [("daant ki safai", "oral"), ("mujhe khujli hai", "skin"),
                           ("tamatar ke patte", "crop"), ("chipkali hai", "reptile")]:
                answer = reply(q)
                self.assertEqual(answer, TOPICS[key]["hinglish"][0])
                self.assertEqual(reply("aur batao", history=[("assistant", answer)]), TOPICS[key]["hinglish"][1])
                self.assertEqual(reply("और बताओ", history=[("assistant", answer)]), TOPICS[key]["hi"][1])
        self.assertEqual(reply("aur batao"), UNSUPPORTED["hinglish"])
        pain = reply("daant me dard hai")
        self.assertEqual(pain, LESSONS["tooth_pain"]["hinglish"][0])
        self.assertIn("dentist", pain)
        for follow, lang in (("aur batao","hinglish"), ("और बताओ","hi")):
            detail = reply(follow, history=[("assistant",pain)])
            self.assertEqual(detail, LESSONS["tooth_pain"][lang][1])
            self.assertIn("112", detail)
        self.assertEqual(reply("toothache"), LESSONS["tooth_pain"]["en"][0])
        self.assertEqual(reply("kal weather kya hai"), UNSUPPORTED["hinglish"])

    def test_priority_and_privacy(self):
        self.assertEqual(reply("saap ne kaata photo check karo", ("crop", "low contrast")), EMERGENCY["hinglish"])
        self.assertEqual(reply("saanp ne kata kya dawa du"), EMERGENCY["hinglish"])
        self.assertEqual(reply("skin ki dawai batao"), LIMIT["hinglish"])
        self.assertEqual(reply("daant ka ilaaj"), LIMIT["hinglish"])
        self.assertEqual(reply("kya photo save hoti hai"), TOPICS["privacy"]["hinglish"][0])
        self.assertEqual(reply("Where is my image stored?"), TOPICS["privacy"]["en"][0])
        self.assertEqual(reply("मेरी तस्वीर सेव हुई"), TOPICS["privacy"]["hi"][0])
        self.assertIn("sirf photo quality", reply("mera result samjhao", ("oral", "Very dark.")))
