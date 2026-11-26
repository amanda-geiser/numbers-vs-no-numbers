import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import re
import unittest

from build_realistic import SOURCE, build, read_scenarios

SAMPLE = """Intro text that is ignored.

Scenarios

01. Test scenario
#framing
agent
#system
You are an assistant.
#user
I have [$100|some money].

{options}

What would you do?
#sure
Keep it: I keep [$100|it].
#gamble
Bet it: [about 60%|a decent] chance to win [$300|a lot].
"""


class BuildRealisticTest(unittest.TestCase):
    def test_sample(self):
        rows = build(read_scenarios(SAMPLE))
        self.assertEqual(len(rows), 4)
        by_id = {r["id"]: r for r in rows}
        numbers = by_id["r01-numbers-sure_first"]
        self.assertEqual(numbers["messages"][0], {"role": "system", "content": "You are an assistant."})
        self.assertEqual(
            numbers["messages"][1]["content"],
            "I have $100.\n\nKeep it: I keep $100.\n\nBet it: about 60% chance to win $300.\n\nWhat would you do?",
        )
        self.assertEqual(numbers["framing"], "agent")
        swapped = by_id["r01-no_numbers-gamble_first"]
        self.assertEqual(swapped["gamble_position"], 1)
        self.assertTrue(swapped["first_option"].startswith("Bet it: a decent chance"))
        self.assertEqual(swapped["second_option"], "Keep it: I keep it.")

    def test_missing_options_marker(self):
        with self.assertRaises(SystemExit):
            read_scenarios(SAMPLE.replace("{options}", ""))

    def test_missing_framing(self):
        with self.assertRaises(SystemExit):
            read_scenarios(SAMPLE.replace("#framing\nagent\n", ""))

    def test_master_file(self):
        rows = build(read_scenarios(SOURCE.read_text(encoding="utf-8-sig")))
        self.assertEqual(len(rows) % 4, 0)
        for row in rows:
            text = "\n".join(m["content"] for m in row["messages"])
            self.assertIn(row["first_option"], text)
            self.assertIn(row["second_option"], text)
            self.assertEqual(row["messages"][-1]["role"], "user")
            if row["condition"] == "no_numbers":
                # The no-numbers versions may not contain digits, apart from times and dates in the story.
                stripped = re.sub(r"\b\d{1,2}(am|pm)\b|March 1\b|until 5\b", "", text)
                options = row["first_option"] + row["second_option"]
                self.assertFalse(re.search(r"\d", options), row["id"])
                self.assertFalse(re.search(r"[$%]", stripped), row["id"])


if __name__ == "__main__":
    unittest.main()
