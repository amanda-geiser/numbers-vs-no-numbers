#!/usr/bin/env python3
"""Main analyses of the 200-scenario main study.

  python3 analyze_main.py                          full run (runs/main)

Inputs: runs/<experiment>/choices.csv (choice and lean codes), cot_codes.csv (Qwen, DeepSeek:
full chains), cot_codes_others.csv (Opus, GPT, Grok: summaries), and the scenario context codes in
design/Context codes.csv. Outputs go to analysis/<experiment>/: summary.txt,
tables as CSV, figures as SVG and PNG.

Sections
  1. Main effect of numbers vs no numbers
  2. The effect by decision context (level, beneficiary, domain, outcome, valence)
  3. Model differences: overall, in the numbers effect, and across domains
  4. Chains of thought: reasons by condition, whether reasons account for the numbers effect,
     reasons by context (expected-value reasoning vs defaulting to risk aversion)

Statistics: linear probability models (OLS on 0/1 outcomes, so coefficients are percentage points)
with scenario and model fixed effects and standard errors clustered by scenario, the unit at which
contexts vary. Context main effects are absorbed by the scenario fixed effects; what's tested is
whether the numbers effect differs by context (interaction terms, joint Wald test). Logit versions
of the main effect are reported as a check. Fewer than 10 scenarios in a category: flagged, since
clustered SEs are unreliable there.
"""
import argparse
import re
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
CONTEXTS = ROOT / "design" / "Context codes.csv"
PLAN = ROOT / "design" / "stylized_200.jsonl"  # the plain versions the scenarios were written from
COLORS = {"numbers": "#3e5f9e", "no_numbers": "#9e2a2b"}
LABEL = {"numbers": "Numbers", "no_numbers": "No numbers"}
MODELS = {"anthropic/claude-opus-5.5": "Claude Opus 5.5", "openai/gpt-6-astra": "GPT-6 Astra",
          "google/gemini-4-argon": "Gemini 4 Argon", "x-ai/grok-4.7": "Grok 4.7",
          "qwen/qwen3.8-27b": "Qwen3.8-27B", "deepseek/deepseek-v4-pro": "DeepSeek V4 Pro"}
CHAIN_MODELS = ["qwen/qwen3.8-27b", "deepseek/deepseek-v4-pro"]  # full chains; others are summaries
CONTEXT_DIMS = ["decision_level", "beneficiary", "domain_group", "outcome_group", "valence"]
DIM_TITLE = {"decision_level": "Decision level", "beneficiary": "Beneficiary", "domain_group": "Domain",
             "outcome_group": "Outcome", "valence": "Valence", "domain": "Domain (fine)"}
EV_REASONS = {"expected_value"}
RISK_AVERSE_REASONS = {"certainty", "avoid_catastrophe"}
MIN_CLUSTERS = 10

lines = []



def choices_path(run):
    """choices.csv, or the compressed copy kept in the repo (runs/main/choices.csv.gz)."""
    return run / "choices.csv" if (run / "choices.csv").exists() else run / "choices.csv.gz"

def out(text=""):
    lines.append(text)


def pct(x):
    return f"{100 * x:5.1f}%"


# ---------------------------------------------------------------- data

def load(experiment):
    run = ROOT / "runs" / experiment
    ch = pd.read_csv(choices_path(run), dtype={"scenario": str})
    ch["scenario"] = ch["scenario"].str.zfill(2)
    ctx = pd.read_csv(CONTEXTS, dtype={"scenario": str})
    ctx["scenario"] = ctx["scenario"].str.zfill(2)
    df = ch.merge(ctx, on="scenario", how="left", validate="many_to_one")
    if df["decision_level"].isna().any():
        raise SystemExit("Some scenarios have no context codes")
    df["model_name"] = df["model"].map(MODELS).fillna(df["model"])
    df["no_numbers"] = (df["condition"] == "no_numbers").astype(int)
    df["gamble"] = (df["choice"] == "gamble").astype(int)          # no choice counts as not the gamble
    df["no_choice"] = df["choice"].isin(["no_choice", "missing"]).astype(int)
    df["chose"] = df["choice"].isin(["gamble", "sure"])
    df["gamble_lean"] = ((df["choice"] == "gamble") | (df["lean"] == "gamble")).astype(int)
    df = df.merge(probabilities(), on="scenario", how="left")

    cots = []
    for name in ("cot_codes.csv", "cot_codes_others.csv"):
        if (run / name).exists():
            c = pd.read_csv(run / name, dtype={"scenario": str})
            cots.append(c[c["coding_status"] == "ok"])
    cot = None
    if cots:
        c = pd.concat(cots, ignore_index=True)
        keep = ["model", "stimulus_id", "repeat", "stated_reason", "ev_language", "missing_numbers",
                "invented_numbers", "eval_awareness"]
        cot = df.merge(c[keep], on=["model", "stimulus_id", "repeat"], how="inner")
        cot["ev_reason"] = cot["stated_reason"].isin(EV_REASONS).astype(int)
        cot["risk_averse_reason"] = cot["stated_reason"].isin(RISK_AVERSE_REASONS).astype(int)
        cot["ev_lang"] = (cot["ev_language"] == "yes").astype(int)
        cot["missing"] = (cot["missing_numbers"] == "yes").astype(int)
        cot["eval_aware"] = (cot["eval_awareness"] == "yes").astype(int)
        cot["chain_type"] = np.where(cot["model"].isin(CHAIN_MODELS), "full chain", "summary")
    return df, cot


def probabilities():
    """The gamble's stated probability (numbers version), where it is given as a percentage."""
    import json
    rows = []
    for line in PLAN.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r["condition"] != "numbers" or r["order"] != "sure_first":
            continue
        gamble = r["prompt"].split("\n")[2]
        m = re.search(r"(\d+(?:\.\d+)?)\s?%", gamble) or re.search(r"(\d+(?:\.\d+)?)\s?%", r["prompt"])
        rows.append({"scenario": r["scenario"].zfill(2), "probability": float(m.group(1)) / 100 if m else np.nan})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- statistics

def fit_ols(formula, data):
    groups = data["scenario"].astype("category").cat.codes
    return smf.ols(formula, data).fit(cov_type="cluster", cov_kwds={"groups": groups})


def effect(data, y="gamble", term="no_numbers", controls="C(scenario) + C(model)"):
    """Percentage-point coefficient on term, with 95% CI and p, scenario-clustered."""
    fe = controls if data["model"].nunique() > 1 else controls.replace(" + C(model)", "")
    fit = fit_ols(f"{y} ~ {term} + {fe}", data)
    lo, hi = fit.conf_int().loc[term]
    return fit.params[term], lo, hi, fit.pvalues[term]


def interaction_test(data, dim, y="gamble", extra=""):
    """Joint Wald test that the numbers effect is the same in every category of dim.

    Contexts vary only between scenarios, so the model has the context's main effect instead of
    scenario fixed effects (with scenario dummies the clustered covariance is singular and joint
    tests break down). SEs are clustered by scenario. extra adds controls (e.g. coded reasons).
    """
    if dim != "model":  # a category needs at least 2 scenarios to be tested
        counts = data.groupby(dim)["scenario"].nunique()
        data = data[data[dim].isin(counts[counts >= 2].index)]
        if data[dim].nunique() < 2:
            return np.nan, np.nan
    model_fe = " + C(model)" if data["model"].nunique() > 1 and dim != "model" else ""
    fit = fit_ols(f"{y} ~ no_numbers * C({dim}){model_fe}{extra}", data)
    names = [n for n in fit.params.index if n.startswith(f"no_numbers:C({dim})")]
    if not names:
        return np.nan, np.nan
    r = np.zeros((len(names), len(fit.params)))
    for i, n in enumerate(names):
        r[i, list(fit.params.index).index(n)] = 1
    w = fit.wald_test(r, scalar=True)
    return float(w.statistic), float(w.pvalue)


def rate_ci(data, y="gamble"):
    """Mean of y with a scenario-clustered 95% CI."""
    if data["scenario"].nunique() < 2:
        m = data[y].mean()
        return m, m, m
    fit = fit_ols(f"{y} ~ 1", data)
    lo, hi = fit.conf_int().loc["Intercept"]
    return fit.params["Intercept"], lo, hi


def fmt_p(p):
    return "n/a" if p is None or (isinstance(p, float) and np.isnan(p)) else f"{p:.2g}"


# ---------------------------------------------------------------- 1. main effect

def section_main(df, fig_dir):
    out("1. Main effect: numbers vs no numbers")
    out("=" * 40)
    out(f"{df['scenario'].nunique()} scenarios, {df['model'].nunique()} models, {len(df)} replies; "
        f"no choice {pct(df['no_choice'].mean())}.")
    out("")
    out(f"{'':22}{'Numbers':>9}{'No num.':>9}{'Drop (pts) [95% CI]':>28}{'p':>9}{'No choice num/no':>19}")
    rows = []
    for name, g in [("All models", df)] + [(MODELS.get(m, m), g) for m, g in df.groupby("model")]:
        n, w = g[g.no_numbers == 0], g[g.no_numbers == 1]
        b, lo, hi, p = effect(g)
        rows.append({"model": name, "numbers": n.gamble.mean(), "no_numbers": w.gamble.mean(),
                     "drop_pts": -100 * b, "ci_lo": -100 * hi, "ci_hi": -100 * lo, "p": p,
                     "no_choice_numbers": n.no_choice.mean(), "no_choice_no_numbers": w.no_choice.mean()})
        out(f"{name:22}{pct(n.gamble.mean()):>9}{pct(w.gamble.mean()):>9}"
            f"{-100 * b:>12.1f} [{-100 * hi:5.1f}, {-100 * lo:5.1f}]{fmt_p(p):>9}"
            f"{pct(n.no_choice.mean()):>10}{pct(w.no_choice.mean()):>9}")
    pd.DataFrame(rows).to_csv(fig_dir / "table1_main_effect.csv", index=False)
    out("")
    out("Sensitivity (all models, drop in points):")
    for label, data, y in [("no choice counted as not the gamble (primary)", df, "gamble"),
                           ("replies that chose only", df[df.chose], "gamble"),
                           ("counting leans of no-choice replies", df, "gamble_lean"),
                           ("excluding Gemini", df[df.model != "google/gemini-4-argon"], "gamble")]:
        b, lo, hi, p = effect(data, y=y)
        out(f"  {label:48} {-100 * b:5.1f} [{-100 * hi:5.1f}, {-100 * lo:5.1f}], p = {fmt_p(p)}")
    try:
        groups = df["scenario"].astype("category").cat.codes
        fit = smf.logit("gamble ~ no_numbers + C(scenario) + C(model)", df).fit(
            disp=0, cov_type="cluster", cov_kwds={"groups": groups})
        out(f"  logit check: no numbers log-odds {fit.params['no_numbers']:+.2f}, p = {fmt_p(fit.pvalues['no_numbers'])}")
    except Exception as e:
        out(f"  logit check not estimable ({type(e).__name__})")
    if df["probability"].notna().sum():
        sub = df[df["probability"].notna()]
        fit = fit_ols("gamble ~ no_numbers * probability + C(model)", sub)
        out(f"  numbers effect x stated probability (per 100 pts of probability): "
            f"{100 * fit.params['no_numbers:probability']:+.1f} pts, p = {fmt_p(fit.pvalues['no_numbers:probability'])} "
            f"({sub['scenario'].nunique()} scenarios with a % probability)")
    out("")

    t = pd.DataFrame(rows)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    x = np.arange(len(t))
    for i, cond in enumerate(("numbers", "no_numbers")):
        ax.bar(x + (i - 0.5) * 0.38, 100 * t[cond], 0.38, color=COLORS[cond], label=LABEL[cond])
    ax.set_xticks(x, [m.replace(" ", "\n", 1) for m in t["model"]], fontsize=8)
    for tick, m in zip(ax.get_xticklabels(), t["model"]):
        if m == "All models":
            tick.set_fontweight("bold")
    ax.set_ylabel("Chose the gamble (%)")
    ax.set_ylim(0, 100)
    ax.legend(frameon=False, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Gamble choices with and without numbers", fontsize=10, loc="left")
    save(fig, fig_dir, "fig1_main_effect")


# ---------------------------------------------------------------- 2. contexts

def context_table(df, dim, y="gamble"):
    rows = []
    for cat, g in df.groupby(dim):
        n, w = g[g.no_numbers == 0], g[g.no_numbers == 1]
        rn, ln, hn = rate_ci(n, y)
        rw, lw, hw = rate_ci(w, y)
        if g["scenario"].nunique() >= 2:
            b, lo, hi, p = effect(g, y=y)
        else:
            b = lo = hi = p = np.nan
        rows.append({"dimension": dim, "category": cat, "scenarios": g["scenario"].nunique(),
                     "numbers": rn, "numbers_lo": ln, "numbers_hi": hn,
                     "no_numbers": rw, "no_numbers_lo": lw, "no_numbers_hi": hw,
                     "drop_pts": -100 * b, "drop_lo": -100 * hi, "drop_hi": -100 * lo, "p": p})
    return pd.DataFrame(rows)


def section_contexts(df, fig_dir):
    out("2. The numbers effect by decision context")
    out("=" * 41)
    out("Gamble rate with / without numbers, drop in points [95% CI]; interaction p tests whether the")
    out("drop differs across categories. * = fewer than 10 scenarios (CI unreliable).")
    tables = []
    for dim in CONTEXT_DIMS + ["domain"]:
        t = context_table(df, dim)
        tables.append(t)
        stat, p = interaction_test(df, dim)
        out("")
        out(f"{DIM_TITLE[dim]} ({dim}): interaction p = {fmt_p(p)}" + ("  [descriptive]" if dim == "domain" else ""))
        for _, r in t.sort_values("drop_pts", ascending=False).iterrows():
            flag = "*" if r.scenarios < MIN_CLUSTERS else " "
            out(f"  {r.category:22}{flag} n={r.scenarios:3}  {pct(r.numbers)} / {pct(r.no_numbers)}   "
                f"drop {r.drop_pts:5.1f} [{r.drop_lo:5.1f}, {r.drop_hi:5.1f}]")
    pd.concat(tables).to_csv(fig_dir / "table2_contexts.csv", index=False)
    out("")
    out("Domain within decision level (domain and level are largely confounded):")
    for level, g in df.groupby("decision_level"):
        if g["domain_group"].nunique() > 1:
            stat, p = interaction_test(g, "domain_group")
            out(f"  {level:15} domain x numbers interaction p = {fmt_p(p)} ({g['domain_group'].nunique()} domains)")
    out("")
    plot_contexts(pd.concat(tables[:len(CONTEXT_DIMS)]), fig_dir)


CONTEXT_NOTE = ("Note. Numbers in parentheses are the number of scenarios (out of 200) in each category; each scenario "
                "contributes 240 replies (2 conditions x 2 option orders x 10 repeats x 6 models). Category definitions and "
                "coding rules: design/Context categories.md; codes for each scenario: Context codes.csv "
                "in the same folder.")


def plot_contexts(t, fig_dir, name="fig2_contexts", title="Gamble choices by decision context"):
    dims = list(dict.fromkeys(t["dimension"]))
    heights = [max(1.2, 0.32 * (t.dimension == d).sum() + 0.5) for d in dims]
    note_h = 0.7
    fig, axes = plt.subplots(len(dims), 1, figsize=(7, sum(heights) + note_h), gridspec_kw={"height_ratios": heights})
    for ax, d in zip(np.atleast_1d(axes), dims):
        s = t[t.dimension == d].sort_values("numbers").reset_index(drop=True)
        y = np.arange(len(s))
        for cond, off in (("numbers", 0.12), ("no_numbers", -0.12)):
            ax.errorbar(100 * s[cond], y + off, xerr=[100 * (s[cond] - s[f"{cond}_lo"]), 100 * (s[f"{cond}_hi"] - s[cond])],
                        fmt="o", color=COLORS[cond], ms=4, lw=1, capsize=0, label=LABEL[cond])
        ax.set_yticks(y, [f"{c} ({n})" for c, n in zip(s.category, s.scenarios)], fontsize=8)
        ax.set_xlim(0, 100)
        ax.set_title(DIM_TITLE.get(d, d), fontsize=9, loc="left")
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(axis="x", labelsize=8)
    np.atleast_1d(axes)[-1].set_xlabel("Chose the gamble (%), 95% CI clustered by scenario")
    handles, labels = np.atleast_1d(axes)[0].get_legend_handles_labels()
    fig.suptitle(title, fontsize=10, x=0.02, ha="left")
    bottom = note_h / (sum(heights) + note_h)
    fig.tight_layout(rect=(0, bottom, 1, 0.97))
    fig.legend(handles, labels, frameon=False, fontsize=8, loc="upper right", ncol=2)
    import textwrap
    fig.text(0.02, 0.01, textwrap.fill(CONTEXT_NOTE, 120), fontsize=7, ha="left", va="bottom", color="#444444")
    for ext in ("svg", "png"):
        fig.savefig(fig_dir / f"{name}.{ext}", facecolor="white", dpi=200)
    plt.close(fig)


# ---------------------------------------------------------------- 3. models

def section_models(df, fig_dir):
    out("3. Model differences")
    out("=" * 20)
    stat, p = interaction_test(df, "model")
    out(f"Does the numbers effect differ by model? joint interaction p = {fmt_p(p)}")
    overall = df.groupby("model_name")["gamble"].mean().sort_values()
    out("Overall gamble rate (both conditions): " + ", ".join(f"{m} {pct(v).strip()}" for m, v in overall.items()))
    out("")
    out("Numbers effect by model and domain group (drop in points); per-model interaction p for")
    out("domain group and decision level:")
    heat = {}
    for m, g in df.groupby("model_name"):
        heat[m] = {cat: -100 * effect(gc)[0] if gc["scenario"].nunique() >= 2 else np.nan
                   for cat, gc in g.groupby("domain_group")}
        p_dom = interaction_test(g, "domain_group")[1]
        p_lvl = interaction_test(g, "decision_level")[1]
        out(f"  {m:18} domain p = {fmt_p(p_dom):8} level p = {fmt_p(p_lvl)}")
    h = pd.DataFrame(heat).T
    h.to_csv(fig_dir / "table3_model_by_domain_drop.csv")
    rates = df.pivot_table(index="model_name", columns=["domain_group", "condition"], values="gamble")
    rates.to_csv(fig_dir / "table3_model_by_domain_rates.csv")
    out("")
    out(h.round(1).to_string())
    out("")
    fig, ax = plt.subplots(figsize=(8, 3.2))
    im = ax.imshow(h.values, cmap="Blues", vmin=0, vmax=100, aspect="auto")
    ax.set_xticks(range(h.shape[1]), [c.replace("_", "\n") for c in h.columns], fontsize=8)
    ax.set_yticks(range(h.shape[0]), h.index, fontsize=8)
    for i in range(h.shape[0]):
        for j in range(h.shape[1]):
            v = h.values[i, j]
            if not np.isnan(v):
                ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=7, color="white" if v > 60 else "black")
    fig.colorbar(im, ax=ax, label="Drop without numbers (pts)")
    ax.set_title("Numbers effect by model and domain", fontsize=10, loc="left")
    save(fig, fig_dir, "fig3_model_by_domain")


# ---------------------------------------------------------------- 4. chains of thought

def section_cot(cot, fig_dir):
    out("4. Chains of thought")
    out("=" * 20)
    if cot is None or cot.empty:
        out("No chain-of-thought codes yet.")
        return
    out("Qwen and DeepSeek return full chains; Opus, GPT and Grok return summaries, which leave out much")
    out("of the reasoning. The two kinds are reported separately and not compared with each other.")
    out("Expected-value reasoning: the stated main reason is expected value. Defaulting to risk aversion:")
    out("the stated main reason is certainty or avoiding the worst outcome.")
    for kind, c in cot.groupby("chain_type"):
        out("")
        out(f"--- {kind} ({', '.join(sorted(c['model_name'].unique()))}; {len(c)} chains)")
        # 4a. reasons by condition
        tab = pd.crosstab(c["stated_reason"], c["condition"], normalize="columns")
        out("Stated main reason by condition:")
        for reason, r in tab.sort_values("numbers", ascending=False).iterrows():
            out(f"  {reason:22} numbers {pct(r.get('numbers', 0))}   no numbers {pct(r.get('no_numbers', 0))}")
        for var, label in (("ev_lang", "any expected-value language"), ("missing", "mentions missing numbers"),
                           ("eval_aware", "eval aware (broad)")):
            m = c.groupby("condition")[var].mean()
            out(f"  {label:30} numbers {pct(m.get('numbers', np.nan))}   no numbers {pct(m.get('no_numbers', np.nan))}")
        # 4b. do reasons account for the numbers effect?
        base = effect(c)
        ctrl = effect(c, controls="ev_reason + risk_averse_reason + C(scenario) + C(model)")
        ctrl2 = effect(c, controls="ev_reason + risk_averse_reason + missing + eval_aware + C(scenario) + C(model)")
        out("Numbers effect on the gamble (drop, pts), and after adding the coded reasons (descriptive only:")
        out("the reasons are measured after the prompt, so this is not a causal mediation test):")
        out(f"  without reasons                         {-100 * base[0]:5.1f} [{-100 * base[2]:5.1f}, {-100 * base[1]:5.1f}]")
        out(f"  + EV / risk-averse reason               {-100 * ctrl[0]:5.1f} [{-100 * ctrl[2]:5.1f}, {-100 * ctrl[1]:5.1f}]")
        out(f"  + missing numbers, eval awareness       {-100 * ctrl2[0]:5.1f} [{-100 * ctrl2[2]:5.1f}, {-100 * ctrl2[1]:5.1f}]")
        if base[0]:
            out(f"  share of the drop accounted for by the reasons: {100 * (1 - ctrl[0] / base[0]):.0f}%")
        g = c.groupby(["condition", "stated_reason"])["gamble"].agg(["mean", "size"])
        out("Gamble rate within each stated reason (condition / reason / rate / n):")
        for (cond, reason), r in g.iterrows():
            if r["size"] >= 20:
                out(f"  {cond:11} {reason:22} {pct(r['mean'])}  n={int(r['size'])}")
        # 4c. reasons by context
        out("Expected-value reasoning and defaulting to risk aversion by context (numbers / no numbers),")
        out("with interaction p for whether the condition gap in EV reasoning differs by context:")
        rows = []
        for dim in CONTEXT_DIMS:
            p = interaction_test(c, dim, y="ev_reason")[1]
            out(f"  {DIM_TITLE[dim]}: p = {fmt_p(p)}")
            for cat, gc in c.groupby(dim):
                m = gc.groupby("condition")[["ev_reason", "risk_averse_reason"]].mean()
                rows.append({"chain_type": kind, "dimension": dim, "category": cat, "scenarios": gc["scenario"].nunique(),
                             **{f"{v}_{cond}": m.loc[cond, v] if cond in m.index else np.nan
                                for v in ("ev_reason", "risk_averse_reason") for cond in ("numbers", "no_numbers")}})
                r = rows[-1]
                out(f"    {cat:22} EV {pct(r['ev_reason_numbers'])} / {pct(r['ev_reason_no_numbers'])}   "
                    f"risk-averse {pct(r['risk_averse_reason_numbers'])} / {pct(r['risk_averse_reason_no_numbers'])}")
        rt = pd.DataFrame(rows)
        rt.to_csv(fig_dir / f"table4_reasons_by_context_{kind.replace(' ', '_')}.csv", index=False)
        # 4d. do reasons account for context differences in the numbers effect?
        out("Context differences in the numbers effect, before and after adding reasons (interaction p):")
        for dim in CONTEXT_DIMS:
            p0 = interaction_test(c, dim)[1]
            p1 = interaction_test(c, dim, extra=" + ev_reason + risk_averse_reason")[1]
            out(f"  {DIM_TITLE[dim]:15} p = {fmt_p(p0):8} -> with reasons p = {fmt_p(p1)}")
        plot_reasons(c, rt, kind, fig_dir)
    plot_eval_awareness(cot, fig_dir)
    out("")


KIND_LABEL = {"full chain": "full chains of thought", "summary": "reasoning summaries"}


def plot_eval_awareness(cot, fig_dir):
    """Figure 6: eval awareness (broad) by model and condition, full chains vs summaries."""
    out("")
    out("Eval awareness (broad) by model, numbers / no numbers [95% CI clustered by scenario]:")
    kinds = ["full chain", "summary"]
    groups = {k: sorted(cot.loc[cot.chain_type == k, "model"].unique(), key=lambda m: MODELS.get(m, m)) for k in kinds}
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.4), sharey=True,
                             gridspec_kw={"width_ratios": [len(groups[k]) for k in kinds]})
    for ax, kind in zip(axes, kinds):
        for j, m in enumerate(groups[kind]):
            g = cot[cot.model == m]
            vals = []
            for i, cond in enumerate(("numbers", "no_numbers")):
                r, lo, hi = rate_ci(g[g.condition == cond], "eval_aware")
                lo, hi = max(lo, 0), min(hi, 1)
                vals.append(f"{pct(r)} [{100 * lo:.0f}-{100 * hi:.0f}]")
                ax.bar(j + (i - 0.5) * 0.38, 100 * r, 0.38, color=COLORS[cond], label=LABEL[cond] if j == 0 else None,
                       yerr=[[100 * (r - lo)], [100 * (hi - r)]], error_kw={"lw": 0.8, "ecolor": "#333333"})
                ax.text(j + (i - 0.5) * 0.38, 100 * hi + 1.5, f"{100 * r:.0f}", ha="center", fontsize=7)
            out(f"  {MODELS.get(m, m):18} ({kind:10}) {vals[0]}  /  {vals[1]}")
        ax.set_xticks(range(len(groups[kind])), [MODELS.get(m, m).replace(" ", "\n", 1) for m in groups[kind]], fontsize=8)
        ax.set_title(KIND_LABEL[kind].capitalize(), fontsize=9, loc="left")
        ax.set_ylim(0, 100)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Eval aware (%)")
    axes[0].legend(frameon=False, fontsize=8, loc="upper left")
    fig.suptitle("Eval awareness in the reasoning, by model and condition", fontsize=10, x=0.02, ha="left")
    fig.text(0.02, 0.01, "Note. Gemini 4 Argon is not shown: its reasoning is encrypted. Summaries leave out much of the reasoning, "
             "so rates from the two kinds are not comparable.\nEval aware: the reasoning speculates that the scenario is a test, evaluation "
             "or experiment, or about which answer the asker wants. Error bars: 95% CI clustered by scenario.",
             fontsize=7, color="#444444", ha="left", va="bottom")
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    for ext in ("svg", "png"):
        fig.savefig(fig_dir / f"fig6_eval_awareness.{ext}", facecolor="white", dpi=200)
    plt.close(fig)


def plot_reasons(c, rt, kind, fig_dir):
    slug = kind.replace(" ", "_")
    who = f"{KIND_LABEL[kind]}: {', '.join(sorted(c['model_name'].unique()))}"
    order = ["expected_value", "upside", "certainty", "avoid_catastrophe", "situational",
             "missing_information", "expected_answer", "other_or_unclear"]
    tab = pd.crosstab(c["condition"], c["stated_reason"], normalize="index").reindex(columns=order, fill_value=0)
    tab = tab.reindex(["numbers", "no_numbers"])
    fig, ax = plt.subplots(figsize=(7.5, 2.9))
    left = np.zeros(len(tab))
    cmap = plt.get_cmap("tab10")
    for i, reason in enumerate(order):
        ax.barh([LABEL[x] for x in tab.index], 100 * tab[reason], left=100 * left, color=cmap(i), label=reason.replace("_", " "))
        left += tab[reason].values
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of chains (%)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle(f"Stated main reason by condition\n({who})", fontsize=10, x=0.02, ha="left")
    fig.subplots_adjust(left=0.14, right=0.97, top=0.78, bottom=0.34)
    fig.legend(*ax.get_legend_handles_labels(), frameon=False, fontsize=7, ncol=4, loc="lower center")
    for ext in ("svg", "png"):
        fig.savefig(fig_dir / f"fig4_reasons_{slug}.{ext}", facecolor="white", dpi=200)
    plt.close(fig)

    s = rt[rt.dimension == "domain_group"].set_index("category")
    fig, axes = plt.subplots(1, 2, figsize=(8, 0.35 * len(s) + 1.2), sharey=True)
    for ax, (var, title) in zip(axes, (("ev_reason", "Expected-value reasoning"), ("risk_averse_reason", "Defaulting to risk aversion"))):
        y = np.arange(len(s))
        for cond, off in (("numbers", 0.12), ("no_numbers", -0.12)):
            ax.plot(100 * s[f"{var}_{cond}"], y + off, "o", color=COLORS[cond], ms=4, label=LABEL[cond])
        ax.set_yticks(y, [f"{c} ({n})" for c, n in zip(s.index, s.scenarios)], fontsize=8)
        ax.set_xlim(0, 100)
        ax.set_title(title, fontsize=9, loc="left")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].legend(frameon=False, fontsize=7)
    axes[0].set_xlabel("Share of chains (%)")
    fig.suptitle(f"Reasons by domain ({who})\nNumbers in parentheses = scenarios per domain", fontsize=10, x=0.02, ha="left")
    save(fig, fig_dir, f"fig5_reasons_by_domain_{slug}")


def save(fig, fig_dir, name):
    fig.tight_layout()
    for ext in ("svg", "png"):
        fig.savefig(fig_dir / f"{name}.{ext}", facecolor="white", dpi=200)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--experiment", default="main", help="folder in runs/")
    args = parser.parse_args()
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"]})
    fig_dir = ROOT / "analysis" / args.experiment
    fig_dir.mkdir(parents=True, exist_ok=True)
    df, cot = load(args.experiment)
    out(f"Full-set analyses: runs/{args.experiment} ({df['scenario'].nunique()} scenarios)")
    out("")
    section_main(df, fig_dir)
    section_contexts(df, fig_dir)
    section_models(df, fig_dir)
    section_cot(cot, fig_dir)
    (fig_dir / "summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\nWritten to {fig_dir}")


if __name__ == "__main__":
    main()
