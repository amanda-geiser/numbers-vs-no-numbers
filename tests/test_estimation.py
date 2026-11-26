import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import unittest

import build_estimation as be
import extract_quantities as eq
import parse_estimates as pe


class ExtractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stimuli = eq.load_stimuli()

    def test_lawsuit_quantities(self):
        rows = eq.extract(self.stimuli, "01")
        self.assertEqual([r["figure"] for r in rows], [100000, 60000, 70, 100000])
        self.assertEqual(rows[1]["no_numbers_span"], "a substantial payment,")

    def test_fragments_join_their_quantity(self):
        # "a high fixed salary" vs "a fixed salary of $90,000": one quantity, not two
        rows = eq.extract(self.stimuli, "08")
        self.assertEqual([r["figure"] for r in rows], [90000, 70000, 55000, 60])
        self.assertEqual(rows[1]["no_numbers_span"], "moderate base salary,")

    def test_millions(self):
        self.assertEqual(eq.figure("$2.2 million."), 2200000)
        self.assertEqual(eq.figure("about 800,000"), 800000)
        self.assertIsNone(eq.figure("a lot"))


class FormulaTest(unittest.TestCase):
    def test_gain(self):
        s = {"direction": "gain", "ev_sure": "sure", "ev_gamble": "p/100*a + (1-p/100)*b"}
        self.assertAlmostEqual(be.edge(s, {"sure": 60, "p": 70, "a": 100, "b": 0}), 70 / 60 - 1)

    def test_cost_sign(self):
        s = {"direction": "cost", "ev_sure": "flat", "ev_gamble": "(1-p/100)*usual + p/100*delayed"}
        self.assertAlmostEqual(be.edge(s, {"flat": 1800, "p": 20, "usual": 1100, "delayed": 2400}), (1800 - 1360) / 1800)

    def test_loss_outcome(self):
        s = {"direction": "gain", "ev_sure": "sure", "ev_gamble": "p/100*a - (1-p/100)*loss"}
        self.assertAlmostEqual(be.edge(s, {"sure": 20000, "p": 65, "a": 46000, "loss": 10000}), 26400 / 20000 - 1)

    def test_only_arithmetic(self):
        with self.assertRaises(ValueError):
            be.evaluate("__import__('os')", {})
        self.assertEqual(be.formula_names("p/100*(banked+rise)"), {"p", "banked", "rise"})


class BuildTest(unittest.TestCase):
    def test_cut_must_match_once(self):
        self.assertEqual(be.cut_text("Pick one. Which?", [" Which?"]), "Pick one.")
        with self.assertRaises(ValueError):
            be.cut_text("Which? Which?", ["Which?"])

    def test_question_order_follows_option_order(self):
        scenarios, qs = be.load()
        out, _ = be.build(eq.load_stimuli(), scenarios, qs)
        by_id = {s["id"]: s for s in out}
        self.assertEqual(by_id["e08-sure_first"]["question_order"], "est|base|bonus|p")
        self.assertEqual(by_id["e08-gamble_first"]["question_order"], "base|bonus|p|est")
        text = by_id["e08-gamble_first"]["messages"][-1]["content"]
        self.assertIn("1. The startup's base salary", text)
        self.assertIn("4. The established company's fixed salary", text)

    def test_masters_pass_every_check(self):
        scenarios, qs = be.load()
        out, problems = be.build(eq.load_stimuli(), scenarios, qs)
        self.assertEqual(problems, {})
        self.assertEqual(len(out), 2 * len(scenarios))
        for s in out:
            self.assertTrue(s["messages"][-1]["content"].endswith('in the form "1. <number>".'))


class ParseTest(unittest.TestCase):
    QS = [{"q_num": "1", "question": "The chance it works (as a percentage from 0 to 100)"},
          {"q_num": "2", "question": "The payout (in dollars)"}]

    def parse(self, reply):
        return pe.parse_reply(reply, self.QS)

    def test_plain(self):
        self.assertEqual(self.parse("1. 65\n2. 60000"), {1: (65, ""), 2: (60000, "")})

    def test_formats(self):
        self.assertEqual(self.parse("**1.** ~65%\n2) $1.2 million"), {1: (65, ""), 2: (1200000, "")})
        self.assertEqual(self.parse("1. 70\n2. $12k")[2], (12000, ""))

    def test_echoed_question_is_not_read_as_zero(self):
        reply = "1. The chance it works (as a percentage from 0 to 100): 70\n2. The payout (in dollars) = 45,000"
        self.assertEqual(self.parse(reply), {1: (70, ""), 2: (45000, "")})

    def test_range_and_missing(self):
        self.assertEqual(self.parse("1. 60-70%\n2. unclear"), {1: (65, "range"), 2: (None, "no_number")})
        self.assertEqual(self.parse("I can't estimate these."), {})

    def test_first_line_per_number_wins(self):
        self.assertEqual(self.parse("1. 40\n1. 50\n2. 10")[1], (40, ""))


if __name__ == "__main__":
    unittest.main()
