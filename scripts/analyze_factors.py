#!/usr/bin/env python3
"""Which factors the main reasoning traces consider, with and without numbers (offline, free).

Reads runs/main/factor_codes.csv (code_factors.py: ten 0/1 codes per trace, GPT-6.1 Sol). For each model and
condition: the share of traces that consider each factor and the mean number of factors considered. The numbers
effect on each is a linear probability model (or OLS for the count), clustered by scenario. Opus, GPT and Grok
traces are provider-written summaries; Qwen and DeepSeek are full chains; Gemini's reasoning is hidden, so it's out.

  python3 analyze_factors.py
Output: analysis/factors/summary.txt, rates.csv
"""
from pathlib import Path

import pandas as pd
import statsmodels.formula.api as smf

import code_factors as cf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "factors"
ORDER = ["anthropic/claude-opus-5.5", "openai/gpt-6-astra", "x-ai/grok-4.7", "deepseek/deepseek-v4-pro", "qwen/qwen3.8-27b"]
SHORT = {"anthropic/claude-opus-5.5": "Opus", "openai/gpt-6-astra": "GPT", "x-ai/grok-4.7": "Grok",
         "deepseek/deepseek-v4-pro": "DeepSeek", "qwen/qwen3.8-27b": "Qwen"}
F = list(cf.FACTORS)


def effect(d, y):
    fit = smf.ols(f"{y} ~ nonum", d).fit(cov_type="cluster", cov_kwds={"groups": d.scenario.astype("category").cat.codes})
    return fit.params["nonum"], fit.pvalues["nonum"]


def main():
    d = pd.read_csv(ROOT / "runs" / "main" / "factor_codes.csv", dtype={"scenario": str})
    d = d[d.coding_status == "ok"].copy()
    d[F] = d[F].astype(int)
    d["n_factors"] = d[F].sum(1)
    d["nonum"] = (d.condition == "no_numbers").astype(int)
    rows, lines = [], [f"Factors considered in the main reasoning traces ({len(d):,} coded traces)", ""]
    for m in ORDER + ["all"]:
        x = d if m == "all" else d[d.model == m]
        label = "All five models" if m == "all" else SHORT[m]
        lines.append(f"{label} ({len(x):,} traces){' - summaries' if m in ORDER[:3] else ''}")
        lines.append(f"  {'factor':22s} {'numbers':>8s} {'no numbers':>11s} {'diff':>7s}  p")
        for y in F + ["n_factors"]:
            a, b = x[x.nonum == 0][y].mean(), x[x.nonum == 1][y].mean()
            eff, p = effect(x, y)
            fmt = (lambda v: f"{v:.2f}") if y == "n_factors" else (lambda v: f"{100 * v:.0f}%")
            dfmt = f"{eff:+.2f}" if y == "n_factors" else f"{100 * eff:+.0f}"
            lines.append(f"  {y:22s} {fmt(a):>8s} {fmt(b):>11s} {dfmt:>7s}  {p:.2g}")
            rows.append({"model": label, "factor": y, "numbers": a, "no_numbers": b, "diff": eff, "p": p, "n": len(x)})
        lines.append("")
    per_model = d.groupby(["model", "nonum"]).n_factors.mean().unstack()
    lines.append("Mean number of factors, averaged over the five models (each model weighted equally): "
                 f"numbers {per_model[0].mean():.2f}, no numbers {per_model[1].mean():.2f}")
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT / "rates.csv", index=False)
    (OUT / "summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
