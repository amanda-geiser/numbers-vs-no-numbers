#!/usr/bin/env python3
"""Reasoning length by condition for each model, from the main replies (offline, free).

Reasoning tokens as reported by each provider (for Opus, GPT and Grok this counts the reasoning the model did, not
the summary it returns). Gemini reports almost none (its reasoning is hidden), so it's left out. Per model: the mean
over scenarios of each scenario's mean tokens, with a 95% bootstrap CI over scenarios, and the ratio of the
no-numbers to the numbers mean; the difference is tested with OLS on log tokens, clustered by scenario.
  python3 scripts/make_length_figure.py
Output: figures/fig10_reasoning_length.png, analysis/reasoning_length/summary.txt
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

import make_blog_figures as mb

RESULTS = mb.ROOT / "runs" / "main" / "reasoning_tokens.csv"  # token counts from the main study's responses
MODELS = ["opus", "gpt", "grok", "deepseek", "qwen"]
IDS = {"opus": "anthropic/claude-opus-5.5", "gpt": "openai/gpt-6-astra", "grok": "x-ai/grok-4.7",
       "deepseek": "deepseek/deepseek-v4-pro", "qwen": "qwen/qwen3.8-27b"}
CONDS = ["no_numbers", "numbers"]
OUT = mb.ROOT / "analysis" / "reasoning_length"


def main():
    d = pd.read_csv(RESULTS, usecols=["model", "condition", "scenario", "reasoning_tokens"], dtype={"scenario": str})
    d = d[d.model.isin(IDS.values())].copy()
    d["m"] = d.model.map({v: k for k, v in IDS.items()})
    d["reasoning_tokens"] = d.reasoning_tokens.fillna(0)
    cell = d.groupby(["m", "scenario", "condition"]).reasoning_tokens.mean().unstack()
    groups = [(["opus", "gpt", "grok"], "Reasoning summaries only"), (["deepseek", "qwen"], "Full chain of thought")]
    fig = plt.figure(figsize=(9.5, 5.2))
    left, gap, total = 0.085, 0.085, 0.89
    unit = (total - gap) / 5
    lines = ["Reasoning tokens per reply, main (mean over scenarios of scenario means; 95% bootstrap CIs)", ""]
    x0 = left
    for gi, (models, heading) in enumerate(groups):
        ax = fig.add_axes([x0, 0.17, unit * len(models), 0.625])
        x0 += unit * len(models) + gap
        w = 0.38
        for k, m in enumerate(models):
            est = {c: mb.boot_mean(cell.loc[m][c]) for c in CONDS}
            for ci, c in enumerate(CONDS):
                mean, lo, hi = est[c]
                x = k + (ci - 0.5) * w
                ax.bar(x, mean, w * 0.92, color=mb.COLORS[c], zorder=2)
                ax.errorbar(x, mean, yerr=[[mean - lo], [hi - mean]], fmt="none", ecolor="#333333", elinewidth=0.9,
                            capsize=2.2, zorder=3)
            t = d[d.m == m].assign(nonum=lambda q: (q.condition == "no_numbers").astype(int),
                                   y=lambda q: np.log1p(q.reasoning_tokens))
            fit = smf.ols("y ~ nonum", t).fit(cov_type="cluster",
                                              cov_kwds={"groups": t.scenario.astype("category").cat.codes})
            ratio = est["no_numbers"][0] / est["numbers"][0]
            lines.append(f"{mb.NAMES[m]:18s} no numbers {est['no_numbers'][0]:7.0f} [{est['no_numbers'][1]:.0f}, "
                         f"{est['no_numbers'][2]:.0f}]  numbers {est['numbers'][0]:7.0f} [{est['numbers'][1]:.0f}, "
                         f"{est['numbers'][2]:.0f}]  ratio {ratio:.2f}  log-OLS p = {fit.pvalues['nonum']:.2g}")
        ax.set_xticks(range(len(models)))
        ax.set_xticklabels([mb.NAMES[m].replace(" ", "\n", 1) for m in models])
        ax.set_xlim(-0.6, len(models) - 0.4)
        ax.tick_params(axis="x", length=0, pad=7, labelsize=mb.LABEL_SIZE)
        ax.yaxis.grid(True, color=mb.GRID, lw=0.8)
        ax.set_axisbelow(True)
        if gi == 0:
            ax.set_ylabel("Mean reasoning tokens per reply", fontsize=mb.LABEL_SIZE + 1, labelpad=8)
        top = ax.get_ylim()[1]
        ax.plot([-0.4, -0.4, len(models) - 0.6, len(models) - 0.6], [top * 1.035, top * 1.05, top * 1.05, top * 1.035],
                color="#9A9A9A", lw=0.9, clip_on=False, solid_joinstyle="miter")
        ax.text((len(models) - 1) / 2, top * 1.075, heading, ha="center", va="bottom", fontsize=mb.LABEL_SIZE,
                color=mb.INK)
        ax.set_ylim(0, top)
    mb.legend(ax, CONDS, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2, handlelength=1.2, columnspacing=1.6)
    leg = ax.get_legend()
    leg.remove()
    h = [plt.Rectangle((0, 0), 1, 1, color=mb.COLORS[c]) for c in CONDS]
    fig.legend(h, [mb.LABELS[c] for c in CONDS], loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=2,
               frameon=False, handlelength=1.2, columnspacing=1.6, fontsize=mb.LABEL_SIZE)
    mb.titles(fig, "Every model reasons longer without numbers",
              "n = 200 scenarios per condition, 20 reasoning traces per scenario per model. Error bars: 95% CIs.")
    mb.save(fig, "fig8_reasoning_length")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
