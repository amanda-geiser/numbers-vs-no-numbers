import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import unittest

from check_realistic import compare, figures


class CheckRealisticTest(unittest.TestCase):
    def test_same_quantities_with_grammar_changes(self):
        old = "There’s [about a 30%|a modest] chance it pays [$15,000|a lot of money]."
        new = "There's [about a 30% chance|a modest chance] it pays [$15,000|a lot of money]."
        self.assertEqual(compare(old, new), [])

    def test_changed_figure(self):
        issues = compare("It pays [$15,000|a lot of money].", "It pays [$16,000|a lot of money].")
        self.assertEqual(len(issues), 1)
        self.assertIn("$15,000", issues[0])

    def test_changed_phrase(self):
        issues = compare("It earns [50|a fair number of] points.", "It saves [50 minutes|a fair amount of time].")
        self.assertEqual(issues, ["no-numbers phrase not found: [a fair number of]"])

    def test_merged_brackets(self):
        old = "[there’s about a 65% chance|chances are] buyers would pay [$460,000|a higher price]"
        new = "[there's about a 65% chance that buyers would pay $460,000|chances are that buyers would pay a higher price]"
        self.assertEqual(compare(old, new), [])

    def test_figures(self):
        self.assertEqual(sorted(figures("[about 70%|most] of [$2,500|a lot] and [4 points|some]").elements()),
                         ["$2,500", "4", "70%"])


if __name__ == "__main__":
    unittest.main()
