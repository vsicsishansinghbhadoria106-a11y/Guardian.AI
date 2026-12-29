"""Synthetic reports only. The assistant never calls an emergency service."""
import unittest
from unittest.mock import patch

from guardian_assistant import (ALERTS, EMERGENCY, BITE_HELP, URGENT, UNSUPPORTED,
                                offline_chat_reply as reply)


class EmergencyRouting(unittest.TestCase):
    def test_priority_before_photo_scope_and_treatment(self):
        cases = [
            (EMERGENCY, "my son was biten by a cobra", "बच्चे को साँप ने काटा", "saamp ne kaatliya"),
            (EMERGENCY, "Snakebite, is it safe to wait?", "करैत ने डसा है", "saanp ne das liya"),
            (BITE_HELP, "a dog scratched me", "बिल्ली ने खरोंच दिया", "bandar ne kaata"),
            (URGENT, "my mouth is swollen and I cannot breathe", "मेरी साँस नहीं आ रही", "saans nahi aa rahi"),
            (URGENT, "I can't swallow", "निगलने में तकलीफ है", "nigalne mein dikkat hai"),
            (URGENT, "lips suddenly swollen", "जीभ सूज गई", "gala sooj gaya"),
            (URGENT, "bleeding won't stop", "खून नहीं रुक रहा", "khoon nahi ruk raha"),
        ]
        with patch("socket.socket", side_effect=AssertionError("Network attempted")):
            for message, *prompts in cases:
                for lang, text in zip(("en","hi","hinglish"),prompts):
                    with self.subTest(text=text):
                        answer = reply(text+" photo treatment", ("oral","No obvious issues."))
                        self.assertEqual(answer, message[lang])
                        self.assertIn("112", answer)
                        self.assertEqual(reply("English please",history=[("assistant",answer)]), message["en"])

    def test_previous_urgent_reply_is_bounded(self):
        for msg in ALERTS.values():
            history = [("assistant", msg["en"])]
            self.assertEqual(reply("can I wait until tomorrow?",history=history),msg["en"])
            self.assertEqual(reply("दवा अभी?",history=history),msg["hi"])
            self.assertEqual(reply("what is the weather?",history=history),UNSUPPORTED["en"])
            self.assertNotIn(reply("more",history=[("user",msg["en"])]),msg.values())
        self.assertEqual(reply("dog bite",history=[("assistant",EMERGENCY["en"])]),BITE_HELP["en"])

    def test_ordinary_phrases(self):
        for text in ("a bit more", "python bit rate", "swollen gums", "breathing exercises",
                     "bleeding gums after brushing", "rash photo", "tomato leaves curling"):
            self.assertFalse(any(reply(text) in a.values() for a in ALERTS.values()),text)
