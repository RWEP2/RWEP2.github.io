# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Abhishek Sengar

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "abstract"))

from rwep_abstract import SMALL_SHOP, answer

EXPECTED_REPLIES = {
    "Can I afford the pizza?": "Yes, with 8 left.",
    "Can I afford the pizza and the pasta?": "No, you are 1 short.",
    "If I add 5, can I afford the pizza and the pasta?": "With 5 more: Yes, with 4 left.",
    "Which is cheaper, the pizza or the pasta?": "The pasta is cheaper, by 3.",
    "Will the toaster arrive before Friday?": "I don't know: no delivery day for toaster is recorded.",
    "Will the kettle arrive before Friday?": "Yes, with 2 days to spare.",
    "Will the kettle arrive before Thursday?": "Yes, with 1 day to spare.",
    "Will the kettle arrive before Wednesday?": "No, it won't arrive in time.",
    "Will the kettle arrive after Friday?": "I can't read that question yet.",
    "Can I afford the pizza before Friday?": "I can't read that question yet.",
    "Can I afford 3 pizza?": "I can't read that question yet.",
    "Tell me a story": "I can't read that question yet.",
    "": "I can't read that question yet.",
}


class AbstractModelReplies(unittest.TestCase):
    def test_each_question_gets_its_exact_reply(self):
        for question, expected in EXPECTED_REPLIES.items():
            with self.subTest(question=question):
                self.assertEqual(answer(question, SMALL_SHOP), expected)

    def test_supposing_extra_money_leaves_the_facts_unchanged(self):
        facts_before = dict(SMALL_SHOP.facts)
        answer("If I add 5, can I afford the pasta?", SMALL_SHOP)
        self.assertEqual(dict(SMALL_SHOP.facts), facts_before)


if __name__ == "__main__":
    unittest.main()
