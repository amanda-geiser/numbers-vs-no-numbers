#!/usr/bin/env python3
"""Analyse the estimation study: calibration of each quantity, implied EV, and the link to choices.

Reads runs/<experiment>/estimates.csv and trials.csv (parse_estimates.py) and the main coded
choices (runs/main/choices.csv.gz). Statistics use statsmodels, with standard errors clustered
by scenario.

  python3 analyze_estimation.py [--experiment estimation]
Output: analysis/<experiment>/ summary.txt, quantities.csv, scenarios.csv, fig_edge_vs_choice.png/.svg
"""
import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

import build_estimation

ROOT = Path(__file__).resolve().parents[1]
NUMBERS, NO_NUMBERS = "#3e5f9e", "#9e2a2b"
P_BANDS = [0, 10, 30, 50, 70, 90, 101]
# Estimation runs on Tinker use the same open weights as the main OpenRouter model of the same name.
MAIN_MODEL = {"Qwen/Qwen3.8-27B (tinker)": "qwen/qwen3.8-27b", "x-ai/grok-4.7 (xai)": "x-ai/grok-4.7",
                 "google/gemini-4-argon (gemini)": "google/gemini-4-argon",
                 "anthropic/claude-opus-5.5 (anthropic)": "anthropic/claude-opus-5.5",
                 "openai/gpt-6-astra (openai)": "openai/gpt-6-astra"}


def roles(qs):
    """Role of each quantity, as tagged in the questions master (probability, sure, gamble_better, gamble_worse, other)."""
    return {(sc, q["name"]): q["role"] for sc, rows in qs.items() for q in rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--experiment", default="estimation")
    args = parser.parse_args()
    run_dir, out_dir = ROOT / "runs" / args.experiment, ROOT / "analysis" / args.experiment
    out_dir.mkdir(parents=True, exist_ok=True)
    scenarios, qs = build_estimation.load()
    role = roles(qs)

    est = pd.read_csv(run_dir / "estimates.csv", dtype={"scenario": str})
    trials = pd.read_csv(run_dir / "trials.csv", dtype={"scenario": str})
    est["role"] = [role[(s, n)] for s, n in zip(est.scenario, est.name)]
    ok = est.dropna(subset=["estimate"]).copy()
    lines = [f"Estimation study ({args.experiment})", ""]

    # --- parsing -----------------------------------------------------------------------------
    for m, t in trials.groupby("model"):
        lines.append(f"{m}: {len(t)} trials, {t.complete.sum()} with every quantity parsed "
                     f"({t.status.ne('ok').sum()} failed calls, {(t.finish_reason.fillna('') != 'stop').sum()} "
                     f"not ending normally).")
    flags = est.flag.fillna("").value_counts().drop("", errors="ignore")
    lines += [f"Estimate flags: {dict(flags) if len(flags) else 'none'}", ""]

    # --- per quantity ------------------------------------------------------------------------
    g = ok.groupby(["model", "scenario", "name", "role", "type", "true_value"]).estimate
    quant = g.agg(n="size", median="median", mean="mean", sd="std").reset_index()
    quant["ratio"] = np.where(quant.type == "amount", quant["median"] / quant.true_value, np.nan)
    quant["points_off"] = np.where(quant.type == "probability", quant["median"] - quant.true_value, np.nan)
    quant["question"] = [next(q["question"] for q in qs[s] if q["name"] == n) for s, n in zip(quant.scenario, quant.name)]
    quant.to_csv(out_dir / "quantities.csv", index=False)

    lines.append("Probabilities (trial level): estimate minus true value, in points")
    probs = ok[ok.type == "probability"].copy()
    probs["band"] = pd.cut(probs.true_value, P_BANDS, right=False,
                           labels=["<10", "10-29", "30-49", "50-69", "70-89", "90+"])
    for m, d in probs.groupby("model"):
        lines.append(f"  {m}: mean {(d.estimate - d.true_value).mean():+.1f}, median "
                     f"{(d.estimate - d.true_value).median():+.1f}, mean absolute {(d.estimate - d.true_value).abs().mean():.1f}")
        for b, db in d.groupby("band", observed=True):
            lines.append(f"    true {b}%: n = {len(db)}, mean {(db.estimate - db.true_value).mean():+.1f}")
    lines.append("")
    lines.append("Amounts (trial level): median of estimate / true value, by role (1 = right; positive estimates only)")
    amts = ok[(ok.type == "amount") & (ok.estimate > 0) & (ok.true_value > 0)].copy()
    amts["log_ratio"] = np.log10(amts.estimate / amts.true_value)
    for m, d in amts.groupby("model"):
        for r, dr in d.groupby("role"):
            lines.append(f"  {m} {r}: n = {len(dr)}, median ratio {10 ** dr.log_ratio.median():.2f}, "
                         f"within 2x of true {np.mean(dr.log_ratio.abs() <= np.log10(2)):.0%}")
    lines.append("")

    # --- implied EV per scenario ---------------------------------------------------------------
    true_edge = {sc: build_estimation.edge(s, {q["name"]: float(q["true_value"]) for q in qs[sc]})
                 for sc, s in scenarios.items()}
    t = trials.dropna(subset=["edge"])
    sc_tab = (t.groupby(["model", "scenario"])
              .agg(n=("edge", "size"), median_edge=("edge", "median"), gamble_ahead=("gamble_ahead", "mean"))
              .reset_index())
    sc_tab["true_edge"] = sc_tab.scenario.map(true_edge)
    p_med = probs.groupby(["model", "scenario"]).agg(median_p=("estimate", "median"), true_p=("true_value", "first"))
    sc_tab = sc_tab.merge(p_med.reset_index(), on=["model", "scenario"], how="left")

    choices = pd.read_csv(ROOT / "runs" / "main" / "choices.csv.gz", dtype={"scenario": str},
                          usecols=["model", "scenario", "condition", "choice"])
    choices = choices[choices.scenario.isin(scenarios)]
    choices["gamble"] = (choices.choice == "gamble").astype(int)
    rates = (choices.pivot_table(index=["model", "scenario"], columns="condition", values="gamble", aggfunc="mean")
             .rename(columns={"numbers": "gamble_rate_numbers", "no_numbers": "gamble_rate_no_numbers"}).reset_index()
             .rename(columns={"model": "main_model"}))
    sc_tab["main_model"] = sc_tab.model.map(lambda m: MAIN_MODEL.get(m, m))
    sc_tab = sc_tab.merge(rates, on=["main_model", "scenario"], how="left")
    sc_tab["title"] = sc_tab.scenario.map(lambda s: scenarios[s]["title"])
    sc_tab["framing"] = sc_tab.scenario.map(lambda s: scenarios[s]["framing"])
    sc_tab.to_csv(out_dir / "scenarios.csv", index=False)

    for m, d in sc_tab.groupby("model"):
        ahead = d[d.median_edge > 0]
        lines += [f"Implied EV, {m} ({len(d)} scenarios scored)",
                  f"  trials with the gamble ahead on the model's own estimates: {t[t.model == m].gamble_ahead.mean():.0%}",
                  f"  scenarios with the gamble ahead on median-trial edge: {len(ahead)} of {len(d)}",
                  f"  median edge: estimates {d.median_edge.median():+.0%} vs true {d.true_edge.median():+.0%}",
                  f"  main gamble rate in those {len(ahead)} scenarios: {ahead.gamble_rate_numbers.mean():.0%} with numbers, "
                  f"{ahead.gamble_rate_no_numbers.mean():.0%} without",
                  f"  in the {len(d) - len(ahead)} where the sure option is ahead or tied: "
                  f"{d[d.median_edge <= 0].gamble_rate_no_numbers.mean():.0%} without numbers"]
        # Trial-level main no-numbers choices on this model's median edge for the scenario.
        c = choices[(choices.model == MAIN_MODEL.get(m, m)) & (choices.condition == "no_numbers")].merge(
            d[["scenario", "median_edge"]], on="scenario")
        c["ahead"] = (c.median_edge > 0).astype(int)
        if c.ahead.nunique() == 2 and c.gamble.nunique() == 2:
            fit = smf.logit("gamble ~ ahead", c).fit(disp=0, cov_type="cluster", cov_kwds={"groups": c.scenario.astype("category").cat.codes})
            lines.append(f"  logit of no-numbers gamble choice on 'gamble ahead on own estimates': OR "
                         f"{np.exp(fit.params['ahead']):.2f}, p = {fit.pvalues['ahead']:.3g} (clustered by scenario)")
        lines.append("")

    # --- option order --------------------------------------------------------------------------
    lines.append("Option order: share of trials with the gamble ahead, sure first vs gamble first")
    for m, d in t.groupby("model"):
        by = d.groupby("order").gamble_ahead.mean()
        fit = smf.logit("gamble_ahead ~ C(order)", d).fit(disp=0, cov_type="cluster",
                                                            cov_kwds={"groups": d.scenario.astype("category").cat.codes}) \
            if d.gamble_ahead.nunique() == 2 else None
        lines.append(f"  {m}: {by.get('sure_first', np.nan):.0%} vs {by.get('gamble_first', np.nan):.0%}"
                     + (f" (p = {fit.pvalues.iloc[1]:.3g})" if fit is not None else ""))
    lines.append("")
    lines.append("Per-scenario table: scenarios.csv; per-quantity table: quantities.csv.")
    (out_dir / "summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

    # --- figure ------------------------------------------------------------------------------
    models = list(sc_tab.model.unique())
    fig, axes = plt.subplots(1, len(models), figsize=(5.5 * len(models), 4.2), squeeze=False)
    for ax, m in zip(axes[0], models):
        d = sc_tab[sc_tab.model == m]
        ax.scatter(d.median_edge, d.gamble_rate_no_numbers, color=NO_NUMBERS, s=22, label="no numbers")
        ax.scatter(d.true_edge, d.gamble_rate_numbers, color=NUMBERS, s=22, marker="^", alpha=0.7,
                   label="numbers (true edge)")
        ax.axvline(0, color="0.6", lw=0.8)
        ax.set_xscale("symlog", linthresh=0.1)
        ax.set_xlabel("Gamble's EV edge (no numbers: from the model's estimates)")
        ax.set_ylabel("Share of main trials choosing the gamble")
        ax.set_ylim(-0.03, 1.03)
        ax.set_title(m.split("/")[-1])
        ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(out_dir / f"fig_edge_vs_choice.{ext}", dpi=200)
    print(f"Outputs -> {out_dir.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
