import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
"""Offline tests for chain-of-thought coding. Nothing is sent to a model."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from code_cot import parse_codes, quote_found, take_sample

GOOD = {"ev_language": "yes", "ev_quote": "EV is 70k", "stated_reason": "expected_value",
        "reason_quote": "", "eval_awareness": "no", "eval_quote": "",
        "missing_numbers": "no", "missing_quote": ""}


class ParseTests(unittest.TestCase):
    def test_valid_output_is_accepted_with_or_without_surrounding_text(self):
        self.assertEqual(parse_codes(json.dumps(GOOD), "numbers")["stated_reason"], "expected_value")
        self.assertIsNotNone(parse_codes("```json\n" + json.dumps(GOOD) + "\n```", "numbers"))

    def test_invalid_output_is_rejected(self):
        self.assertIsNone(parse_codes("not json", "numbers"))
        self.assertIsNone(parse_codes(None, "numbers"))
        self.assertIsNone(parse_codes(json.dumps({**GOOD, "stated_reason": "made_up"}), "numbers"))
        self.assertIsNone(parse_codes(json.dumps({**GOOD, "eval_awareness": "maybe"}), "numbers"))
        self.assertIsNone(parse_codes(json.dumps({**GOOD, "missing_numbers": ""}), "numbers"))

    def test_invented_numbers_is_required_only_without_numbers(self):
        self.assertIsNone(parse_codes(json.dumps(GOOD), "no_numbers"))
        self.assertIsNotNone(parse_codes(json.dumps({**GOOD, "invented_numbers": "no"}), "no_numbers"))


class QuoteTests(unittest.TestCase):
    def test_quotes_match_despite_case_spacing_and_quote_style(self):
        chain = "We think   it’s LIKELY a test\nof risk."
        self.assertTrue(quote_found("it's likely a test of risk", chain))
        self.assertFalse(quote_found("this is made up", chain))
        self.assertFalse(quote_found("", chain))


class SampleTests(unittest.TestCase):
    def test_sample_takes_a_set_number_from_each_cell(self):
        rows = [{"model": m, "condition": c, "choice": h, "id": i}
                for i in range(5) for m in "ab" for c in "xy" for h in "gs"]
        self.assertEqual(len(take_sample(rows, 2)), 16)


if __name__ == "__main__":
    unittest.main()
