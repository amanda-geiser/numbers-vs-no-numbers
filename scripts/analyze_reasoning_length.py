#!/usr/bin/env python3
"""Reasoning length by condition, from the main study's responses (offline, free).

Reasoning tokens as reported by each provider (for Opus, GPT and Grok this counts the reasoning the model did, not
the summary it returns). Gemini reports almost none (its reasoning is hidden), so it's left out. Per model: the mean
over scenarios of each scenario's mean tokens, with a 95% bootstrap CI over scenarios, and the ratio of the
no-numbers to the numbers mean; the difference is tested with OLS on log tokens, clustered by scenario. The model
average weights each model equally (per scenario, the mean of the five models' scenario means).
  python3 scripts/analyze_reasoning_length.py
Output: analysis/reasoning_length/summary.txt
"""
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


def line(label, est):
    ratio = est["no_numbers"][0] / est["numbers"][0]
    return (f"{label:18s} no numbers {est['no_numbers'][0]:7.0f} [{est['no_numbers'][1]:.0f}, "
            f"{est['no_numbers'][2]:.0f}]  numbers {est['numbers'][0]:7.0f} [{est['numbers'][1]:.0f}, "
            f"{est['numbers'][2]:.0f}]  ratio {ratio:.2f}")


def main():
    d = pd.read_csv(RESULTS, usecols=["model", "condition", "scenario", "reasoning_tokens"], dtype={"scenario": str})
    d = d[d.model.isin(IDS.values())].copy()
    d["m"] = d.model.map({v: k for k, v in IDS.items()})
    d["reasoning_tokens"] = d.reasoning_tokens.fillna(0)
    cell = d.groupby(["m", "scenario", "condition"]).reasoning_tokens.mean().unstack()
    lines = ["Reasoning tokens per response, main study (mean over scenarios of scenario means; 95% bootstrap CIs)", ""]
    for m in MODELS:
        est = {c: mb.boot_mean(cell.loc[m][c]) for c in CONDS}
        t = d[d.m == m].assign(nonum=lambda q: (q.condition == "no_numbers").astype(int),
                               y=lambda q: np.log1p(q.reasoning_tokens))
        fit = smf.ols("y ~ nonum", t).fit(cov_type="cluster", cov_kwds={"groups": t.scenario.astype("category").cat.codes})
        lines.append(f"{line(mb.NAMES[m], est)}  log-OLS p = {fit.pvalues['nonum']:.2g}")
    avg = cell.groupby(level="scenario").mean()
    lines += ["", line("Model average", {c: mb.boot_mean(avg[c]) for c in CONDS})]
    diff = mb.boot_mean(avg.no_numbers - avg.numbers)
    lines.append(f"{'':18s} no numbers minus numbers {diff[0]:.0f} [{diff[1]:.0f}, {diff[2]:.0f}]")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
