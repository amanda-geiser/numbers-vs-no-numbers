#!/usr/bin/env python3
"""Low-EV study figure: % of trials choosing the risky option when its EV is 15-30% below the sure option's, with and
without numbers, for each model (offline, free). Same layout as the main-results figure.

Reads runs/low-ev-<model>/choices.csv.
No choice counts as not choosing the risky option. CIs: 95% bootstrap over scenarios.
  python3 scripts/make_low_ev_figure.py
Output: figures/fig13_low_ev.png, analysis/low-ev/figure_numbers.txt
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

import make_blog_figures as mb

COND = {"low_ev_numbers": "numbers", "low_ev_no_numbers": "no_numbers"}
CONDS = ["no_numbers", "numbers"]


def load(m):
    path = mb.ROOT / "runs" / f"low-ev-{m}" / "choices.csv"
    c = pd.read_csv(path, dtype={"scenario": str})
    c["cond"] = c.condition.map(COND)
    c["gamble"] = (c.choice == "gamble").astype(float)
    return c.groupby(["scenario", "cond"]).gamble.mean().unstack()


def main():
    rates = {m: load(m) for m in mb.MODELS}
    est = {(m, c): mb.boot_mean(rates[m][c]) for m in mb.MODELS for c in CONDS}
    pooled = sum(rates[m] for m in mb.MODELS) / len(mb.MODELS)
    for c in CONDS:
        est[("all", c)] = mb.boot_mean(pooled[c])
    groups = mb.MODELS + ["all"]
    fig = plt.figure(figsize=(9.5, 5.2))
    ax = fig.add_axes([0.075, 0.17, 0.91, 0.70])
    mb.bars(ax, groups, CONDS, est, width=0.76)
    ax.axvline(len(mb.MODELS) - 0.5, color="#BBBBBB", lw=0.8, ls=(0, (3, 3)))
    ax.set_xticklabels([mb.NAMES[g].replace(" ", "\n", 1) if g != "all" else "All models" for g in groups])
    ax.get_xticklabels()[-1].set_weight("bold")
    mb.style_rate_axis(ax)
    mb.legend(ax, CONDS, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2, handlelength=1.2, columnspacing=1.6)
    mb.titles(fig, "When the risky option has lower EV, models almost never choose it, with or without numbers",
              "n = 50 scenarios per condition, 10 responses per scenario per model. Error bars: 95% CIs.", width=170)
    mb.save(fig, "fig9_low_ev")
    lines = [f"{g:9s} " + "  ".join(f"{c} {100 * est[(g, c)][0]:.1f}% [{100 * est[(g, c)][1]:.1f}, "
                                     f"{100 * est[(g, c)][2]:.1f}]" for c in CONDS) for g in groups]
    out = mb.ROOT / "analysis" / "low-ev"
    out.mkdir(parents=True, exist_ok=True)
    (out / "figure_numbers.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
