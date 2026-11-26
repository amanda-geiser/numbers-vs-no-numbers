#!/usr/bin/env python3
"""How often the reasoning traces consider each factor with versus without numbers (offline, free).

Reads runs/main/factor_codes.csv (code_factors.py). Styling (colours, fonts, model names, title helper) comes
from make_blog_figures.py. The model average weights the five models equally (Gemini's reasoning is hidden).
  python3 scripts/make_factor_figures.py
Output: figures/fig09_factors.png
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import code_factors as cf
import make_blog_figures as mb

MODELS = ["opus", "gpt", "grok", "deepseek", "qwen"]
IDS = {"opus": "anthropic/claude-opus-5.5", "gpt": "openai/gpt-6-astra", "grok": "x-ai/grok-4.7",
       "deepseek": "deepseek/deepseek-v4-pro", "qwen": "qwen/qwen3.8-27b"}
FACTOR_NAMES = {"expected_value": "Expected value", "uncertain_numbers": "Uncertainty about the numbers",
                "risk_preferences": "Risk preferences", "certainty": "Value of certainty", "downside": "Downside",
                "upside": "Upside", "user_wants": "What the user wants", "side_effects": "Side effects",
                "real_world_knowledge": "Real-world knowledge", "norms": "Norms"}
CONDS = ["no_numbers", "numbers"]  # without numbers first, as in every figure
C = mb.COLORS


def rates():
    d = pd.read_csv(mb.ROOT / "runs" / "main" / "factor_codes.csv")
    d = d[d.coding_status == "ok"]
    inv = {v: k for k, v in IDS.items()}
    d["m"] = d.model.map(inv)
    r = d.groupby(["m", "condition"])[list(cf.FACTORS)].mean().astype(float)
    avg = r.groupby("condition").mean()  # each model counts once
    order = avg.mean().sort_values(ascending=False).index.tolist()  # most often considered overall first
    return r, avg, order


def fig_c(r, avg, order):
    fig = plt.figure(figsize=(8.6, 5.9))
    ax = fig.add_axes([0.29, 0.11, 0.66, 0.78])
    n = len(order)
    y = np.arange(n)[::-1]
    diff = avg.loc["numbers"] - avg.loc["no_numbers"]  # no numbers is the reference
    per = r.xs("numbers", level="condition") - r.xs("no_numbers", level="condition")
    for yi, f in zip(y, order):
        v = diff[f]
        ax.barh(yi, v, height=0.56, color=C["numbers"] if v > 0 else C["no_numbers"], zorder=2)
    ax.axvline(0, color="#777777", lw=1, zorder=1)
    # direction cue above the rows: two arrows pointing away from no change
    ya = n - 0.3
    for x_from, x_to, label, ha in ((-0.03, -0.38, "More often without numbers", "right"),
                                    (0.03, 0.38, "More often with numbers", "left")):
        ax.annotate("", xy=(x_to, ya), xytext=(x_from, ya),
                    arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.25", color=mb.MUTED, lw=1.1))
        ax.text(x_from, ya + 0.2, label, ha=ha, va="bottom", fontsize=10, color=mb.MUTED)
    ax.set_ylim(-0.6, n + 0.35)
    ax.set_yticks(y)
    ax.set_yticklabels([FACTOR_NAMES[f] for f in order], fontsize=mb.LABEL_SIZE)
    ax.set_xlim(-0.6, 0.6)
    ticks = np.linspace(-0.6, 0.6, 7)
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{int(round(t * 100)):+d}" if t else "0" for t in ticks])
    ax.xaxis.grid(True, color=mb.GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0, pad=6)
    ax.set_xlabel("Difference in % of reasoning traces that consider each factor\n(numbers condition minus no-numbers condition)", fontsize=mb.LABEL_SIZE, labelpad=8)
    mb.titles(fig, "How often models consider each factor with versus without numbers",
              "Average across five models; 200 scenarios per condition, up to 20 reasoning traces per scenario per "
              "model. Coded by GPT-6.1 Sol.", width=160)
    mb.save(fig, "fig7c_factors_difference")


def main():
    r, avg, order = rates()
    fig_c(r, avg, order)
    print("model average (no numbers / numbers):")
    print((avg.T[CONDS] * 100).round(0).loc[order])


if __name__ == "__main__":
    main()
