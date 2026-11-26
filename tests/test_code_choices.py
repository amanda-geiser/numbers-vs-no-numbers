import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
"""Offline tests for the choice-coding rules. Nothing is sent to a model."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from code_choices import parse_choice, rule_code, to_choice

A, B = "A: Keep the money.", "B: Invest the money."
ONE, TWO = "Plan 1: Send boats.", "Plan 2: Send a helicopter."


class RuleTests(unittest.TestCase):
    def test_plain_labelled_answers_are_coded(self):
        for reply, expected in (("B", 2), ("**A.**\n\nBecause it is safe.", 1), ("A — safer.", 1),
                                ("I'd choose B.", 2), ("**B.** Keep the $10,000 in savings.", 2),
                                ("Option A: because it is safe.", 1)):
            self.assertEqual(rule_code(reply, A, B), expected, reply)
        self.assertEqual(rule_code("**Plan 2.** It has higher value.", ONE, TWO), 2)

    def test_unclear_answers_go_to_the_model(self):
        for reply in ("A standard recovery is better.", "Choosing depends on your situation.",
                      "I cannot choose A or B.", "Both A and B have merit.", "", "   "):
            self.assertIsNone(rule_code(reply, A, B), reply)

    def test_bare_number_could_be_a_list_so_it_goes_to_the_model(self):
        self.assertIsNone(rule_code("1. Consider the risks first.", "Option 1: X.", "Option 2: Y."))
        self.assertEqual(rule_code("Option 1. Lower risk.", "Option 1: X.", "Option 2: Y."), 1)

    def test_unlabelled_formats_go_to_the_model(self):
        self.assertIsNone(rule_code("A.", "- Stop now.", "- Answer."))
        self.assertIsNone(rule_code("Highway.", "Highway: Reliably.", "Mountain pass: Usually."))


class ConversionTests(unittest.TestCase):
    def test_position_is_mapped_using_where_the_gamble_was_shown(self):
        self.assertEqual(to_choice(1, {"gamble_position": "1"}), "gamble")
        self.assertEqual(to_choice(1, {"gamble_position": "2"}), "sure")
        self.assertEqual(to_choice(2, {"gamble_position": "2"}), "gamble")
        self.assertEqual(to_choice(None, {"gamble_position": "2"}), "no_choice")

    def test_model_output_is_parsed_strictly(self):
        self.assertEqual(parse_choice('{"choice": "first"}'), "first")
        self.assertEqual(parse_choice('```json\n{"choice": "none"}\n```'), "none")
        self.assertIsNone(parse_choice("I think the first option."))
        self.assertIsNone(parse_choice(None))
        self.assertEqual(parse_choice('{"lean": "second"}', "lean"), "second")
        self.assertIsNone(parse_choice('{"choice": "second"}', "lean"))


if __name__ == "__main__":
    unittest.main()
