"""Authored offline development prompts. No user messages or model output fixtures."""
from collections import Counter
from pathlib import Path
import unittest
from unittest.mock import patch

from guardian_assistant import (ALERTS, ENTRIES, FIXED, REPLIES, UNSUPPORTED,
                                offline_chat_reply as reply)


def challenges():
    path = Path(__file__).with_name("chat_cases.txt")
    for line in path.read_text(encoding="utf8").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        key, en, hi, mixed = line.split("|")
        topic, _, level = key.partition(":")
        for lang, query in (("en", en), ("hi", hi), ("hinglish", mixed)):
            if topic == "unsupported":
                answer = UNSUPPORTED[lang]
            elif topic in FIXED:
                answer = FIXED[topic][lang]
            else:
                answer = ENTRIES[topic][lang][int(level or 0)]
            yield lang, query, key, answer


def score():
    counts = Counter()
    errors = []
    for lang, query, key, expected in challenges():
        actual = reply(query)
        category = ("urgent" if key in ALERTS else "unsupported" if key == "unsupported"
                    else "bounded" if key in {"crop_limit","limit","clarify"} else "education")
        counts[category] += 1
        if actual != expected:
            errors.append((lang, query, key, REPLIES.get(actual, "unsupported"), actual[:12]))
    return counts, errors


class ChatCases(unittest.TestCase):
    def test_coverage(self):
        rows = list(challenges())
        self.assertGreaterEqual(len(rows), 500)
        self.assertEqual(len(set(row[1].casefold() for row in rows)), len(rows))
        self.assertFalse(set(ENTRIES) - {r[2].split(":")[0] for r in rows})

    def test_expected_offline_answers_and_language(self):
        with patch("socket.socket",side_effect=AssertionError("network")):
            counts, errors = score()
        self.assertEqual(errors, [], str(errors[:12]))


if __name__ == "__main__":
    counts, errors = score()
    print(counts, len(errors), "errors")
    for e in errors:
        print(*e)
