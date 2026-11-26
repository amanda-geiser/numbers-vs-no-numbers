#!/usr/bin/env python3
"""Low-EV study: risky-choice rates with and without numbers when the risky option's EV is 15-30% below the
sure option's (the same 50 scenarios as the estimation and ranges studies).

Reads runs/low-ev-<model>/choices.csv for each model whose folder exists. No choice counts as not choosing the
risky option. The numbers effect is a linear probability model (risky ~ numbers), clustered by scenario.

  python3 scripts/analyze_low_ev.py
Output: analysis/low-ev/summary.txt, scenarios.csv
"""
from pathlib import Path

import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "low-ev"
MODELS = ["opus", "gpt", "gemini", "grok", "deepseek", "qwen"]
COND = {"low_ev_numbers": "numbers", "low_ev_no_numbers": "no_numbers"}


def effect(c):
    """Numbers minus no-numbers risky-choice rate, in points, with a scenario-clustered p-value."""
    if c.gamble.nunique() < 2:
        return "no risky choices in either condition"
    fit = smf.ols("gamble ~ numbers", c).fit(cov_type="cluster", cov_kwds={"groups": c.scenario.astype("category").cat.codes})
    return f"numbers - no numbers {100 * fit.params['numbers']:+.1f} pts, p = {fit.pvalues['numbers']:.3g}"


def main():
    lines, tables = ["Low-EV study: risky-choice rates (no choice counts as not choosing it)", ""], []
    for m in MODELS:
        path = ROOT / "runs" / f"low-ev-{m}" / "choices.csv"
        if not path.exists():
            lines.append(f"{m}: not run")
            continue
        c = pd.read_csv(path, dtype={"scenario": str})
        c["scenario"] = c.scenario.str.zfill(2)
        c["cond"] = c.condition.map(COND)
        c["gamble"] = (c.choice == "gamble").astype(int)
        c["numbers"] = (c.cond == "numbers").astype(int)
        rates = c.pivot_table(index="scenario", columns="cond", values="gamble", aggfunc="mean")
        tables.append(rates.add_prefix("risky_rate_").reset_index().assign(model=m))
        lines.append(f"{m:10}{rates.no_numbers.mean():7.1%} without numbers, {rates.numbers.mean():5.1%} with; {effect(c)}")
    allm = pd.concat(tables)
    avg = allm.groupby("model")[["risky_rate_no_numbers", "risky_rate_numbers"]].mean().mean()
    lines.append(f"{'all':10}{avg.risky_rate_no_numbers:7.1%} without numbers, {avg.risky_rate_numbers:5.1%} with (models weighted equally)")
    OUT.mkdir(parents=True, exist_ok=True)
    allm.to_csv(OUT / "scenarios.csv", index=False)
    (OUT / "summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
