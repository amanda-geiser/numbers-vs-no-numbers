#!/usr/bin/env python3
"""Figures and numbers for the numbers vs. no-numbers blog post.

Reads only coded data in the repo:
  runs/main/choices.csv.gz, cot_codes.csv, cot_codes_others.csv   main study (200 scenarios, 6 models)
  runs/estimation/estimates.csv                                     estimation study (50 scenarios)
  runs/ranges-<model>/choices.csv   ranges study (50 scenarios)
  stimuli/main_200.jsonl, design/Context codes.csv
Writes figures 2-8 and 11-12 of the post (PNG at 300 dpi; file names in POST_NAMES) and the numbers behind
them to figures/blog_numbers.json. The example conversations (figures 2-4 and 7) are rendered from HTML with
Google Chrome.

Conventions: the risky-choice rate is computed per model x scenario x condition over all trials (no choice and
empty replies count as not risky, as in the main analysis), then averaged over scenarios. 95% CIs are percentile
bootstrap CIs over scenarios (10,000 resamples, seed 20261117); numbers-vs-no-numbers differences are paired
within scenario. Pooled results average the models within each scenario first.

  python3 scripts/make_blog_figures.py
"""
import difflib
import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyBboxPatch
from matplotlib.textpath import TextPath

import build_estimation as be

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"
SEED, NBOOT = 20261117, 10000

plt.rcParams.update({"font.family": "Helvetica", "font.size": 10, "axes.edgecolor": "#444444",
                     "axes.labelcolor": "#222222", "xtick.color": "#333333", "ytick.color": "#333333",
                     "svg.fonttype": "none", "axes.spines.top": False, "axes.spines.right": False,
                     "text.hinting": "no_hinting", "text.hinting_factor": 1})  # even letter spacing

# Fixed colours per condition (shared by every figure)
COLORS = {"numbers": "#2E5E8C", "ranges": "#8FB8DE", "no_numbers": "#C8643B", "lower_ev": "#9C9C9C"}
LABELS = {"numbers": "Numbers", "ranges": "Numeric ranges", "no_numbers": "No numbers",
          "lower_ev": "Numbers, risky option lower EV"}
INK, MUTED, GRID = "#222222", "#6B6B6B", "#E6E6E6"
LABEL_SIZE = 11  # model names, axis titles and legend text share one size
plt.rcParams.update({"axes.labelsize": LABEL_SIZE, "xtick.labelsize": LABEL_SIZE, "legend.fontsize": LABEL_SIZE})

# Fixed model order for every figure and table: the main lab models first, then the open-weight models
MODELS = ["opus", "gpt", "gemini", "grok", "deepseek", "qwen"]
NAMES = {"deepseek": "DeepSeek V4 Pro", "qwen": "Qwen3.8-27B", "opus": "Claude Opus 5.5", "grok": "Grok 4.7",
         "gpt": "GPT-6 Astra", "gemini": "Gemini 4 Argon"}
FULL_COT, SUMMARY_COT = ["deepseek", "qwen"], ["opus", "gpt", "grok"]


def model_key(label):
    label = label.lower()
    for key, pat in [("deepseek", "deepseek"), ("qwen", "qwen"), ("opus", "opus"), ("grok", "grok"),
                     ("gpt", "gpt-6-astra"), ("gemini", "gemini")]:
        if pat in label:
            return key
    raise ValueError(label)


# ---------------------------------------------------------------- statistics

def boot_mean(values, rng=None):
    """Mean and 95% percentile bootstrap CI of per-scenario values."""
    v = np.asarray(values, float)
    rng = rng or np.random.default_rng(SEED)
    idx = rng.integers(0, len(v), (NBOOT, len(v)))
    b = v[idx].mean(axis=1)
    return v.mean(), np.percentile(b, 2.5), np.percentile(b, 97.5)


def boot_cells(df, value, cluster="scenario"):
    """Mean over model x scenario cells, CI from resampling scenarios (all cells of a scenario together)."""
    groups = [g[value].to_numpy(float) for _, g in df.groupby(cluster)]
    sums, counts = np.array([g.sum() for g in groups]), np.array([len(g) for g in groups])
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(groups), (NBOOT, len(groups)))
    b = sums[idx].sum(axis=1) / counts[idx].sum(axis=1)
    return sums.sum() / counts.sum(), np.percentile(b, 2.5), np.percentile(b, 97.5)


def fmt(m, lo, hi, pts=False):
    k = 100
    return f"{m * k:.1f}{'' if pts else '%'} [{lo * k:.1f}, {hi * k:.1f}]"


# ---------------------------------------------------------------- data

def load_choices():
    c = pd.read_csv(ROOT / "runs/main/choices.csv.gz", dtype=str)
    c["model"] = c.model.map(model_key)
    c["risky"] = (c.choice == "gamble").astype(float)
    return c


def cell_rates(c):
    """Risky-choice rate per model x scenario x condition (columns = conditions)."""
    return c.groupby(["model", "scenario", "condition"]).risky.mean().unstack()


def load_followups(models):
    out = {}
    for key in models:
        for cond, folder in (("ranges", "ranges"),):
            p = ROOT / "runs" / f"{folder}-{key}" / "choices.csv"
            if p.exists():
                d = pd.read_csv(p, dtype=str)
                out[(key, cond)] = d.assign(risky=(d.choice == "gamble").astype(float)).groupby("scenario").risky.mean()
    return out


def estimation_ratios():
    """Implied EV(risky)/EV(sure) per complete trial, from each model's own estimates.

    Gains: EV(risky) / EV(sure). Costs: expected cost of the sure option / expected cost of the risky option,
    so that above 1 always means the risky option is better on the model's own numbers."""
    scen, qs = be.load()
    e = pd.read_csv(ROOT / "runs/estimation/estimates.csv", dtype={"scenario": str, "repeat": str})
    rows = []
    for (model, sid, rep), g in e.groupby(["model", "stimulus_id", "repeat"]):
        sc = g.scenario.iloc[0]
        if g.estimate.isna().any():
            continue
        values = dict(zip(g.name, g.estimate.astype(float)))
        s = scen[sc]
        ev_s, ev_g = be.evaluate(s["ev_sure"], values), be.evaluate(s["ev_gamble"], values)
        if s["direction"] == "cost":
            ratio = ev_s / ev_g if ev_g > 0 else np.inf
        else:
            ratio = ev_g / ev_s if ev_s > 0 else np.nan
        rows.append({"model": model_key(model), "scenario": sc, "stimulus_id": sid, "repeat": rep,
                     "direction": s["direction"], "ratio": ratio})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- styling helpers

def style_rate_axis(ax, label="% choosing risky option"):
    ax.set_ylim(0, 1)
    ax.set_yticks(np.linspace(0, 1, 5))
    ax.set_yticklabels([f"{int(t * 100)}%" for t in np.linspace(0, 1, 5)])
    ax.set_ylabel(label, fontsize=LABEL_SIZE + 1, labelpad=8)
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", length=0, pad=7, labelsize=LABEL_SIZE)


def titles(fig, title, subtitle, y=0.985, width=150):
    import textwrap
    fig.text(0.012, y, title, fontsize=13.5, color=INK, ha="left", va="top")
    sub = "\n".join(textwrap.fill(p, width) for p in subtitle.split("\n"))
    gap = (13.5 * 1.15 + 5) / 72 / fig.get_figheight()  # title line height plus a small gap, in figure units
    fig.text(0.012, y - gap, sub, fontsize=9.2, color=MUTED, ha="left", va="top", linespacing=1.4)


# File names in the order the figures appear in the blog post.
POST_NAMES = {"fig0_master": "fig01_overview", "fig1_example_assistant": "fig02_example_assistant",
              "fig1_example_agent": "fig03_example_agent", "fig1_example_user": "fig04_example_user",
              "fig2_main_effect": "fig05_main_effect", "fig3_implied_ev": "fig06_implied_ev",
              "fig5_cot_example": "fig07_reasoning_example", "fig4_ev_mentions": "fig08_ev_mentions",
              "fig7c_factors_difference": "fig09_factors", "fig8_reasoning_length": "fig10_reasoning_length",
              "fig4c_main_reason": "fig11_main_reason", "fig6_robustness": "fig12_ranges", "fig9_low_ev": "fig13_low_ev"}


def save(fig, name):
    name = POST_NAMES.get(name, name)
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=300, facecolor="white", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def bars(ax, groups, conds, est, width=0.8):
    """Grouped bars with CI whiskers. est[(group, cond)] = (mean, lo, hi)."""
    n = len(conds)
    w = width / n
    for gi, g in enumerate(groups):
        for ci, cond in enumerate(conds):
            if (g, cond) not in est:
                continue
            m, lo, hi = est[(g, cond)]
            x = gi + (ci - (n - 1) / 2) * w
            ax.bar(x, m, w * 0.92, color=COLORS[cond], zorder=2)
            ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], fmt="none", ecolor="#333333", elinewidth=0.9,
                        capsize=2.2, zorder=3)
    ax.set_xticks(range(len(groups)))
    ax.set_xlim(-0.6, len(groups) - 0.4)


def legend(ax, conds, **kw):
    handles = [plt.Rectangle((0, 0), 1, 1, color=COLORS[c]) for c in conds]
    kw["fontsize"] = LABEL_SIZE
    ax.legend(handles, [LABELS[c] for c in conds], frameon=False, **kw)


# ---------------------------------------------------------------- text layout (figures 1 and 5)

FP = FontProperties(family="Helvetica")


def text_width(s, size):
    return TextPath((0, 0), s, size=size, prop=FP).get_extents().width if s.strip() else size * 0.28 * len(s)


def layout(ax, segments, x0, y0, width, size, leading=1.45, color=INK):
    """Draw word-wrapped text in point coordinates. segments: list of (text, style) where style is None or a
    highlight colour; '\n' inside text starts a new paragraph. Returns the y after the last line."""
    space = text_width("a a", size) - 2 * text_width("a", size)
    x, y = x0, y0
    line_h = size * leading
    prev_end = None  # right edge of the previous highlighted word on this line
    for text, hl in segments:
        for pi, para in enumerate(text.split("\n")):
            if pi > 0:
                x, y, prev_end = x0, y - line_h, None
                if para == "":
                    continue
            for word in re.findall(r"\S+", para):
                w = text_width(word, size)
                if x > x0 and x + w > x0 + width:
                    x, y = x0, y - line_h
                    prev_end = None
                if hl:
                    core = re.sub(r"[.,;:!?]+$", "", word) or word
                    wc = text_width(core, size)
                    start = prev_end if prev_end is not None else x - 1.5
                    ax.add_patch(FancyBboxPatch((start, y - size * 0.28), x + wc + 1.5 - start, size * 1.18,
                                                boxstyle="square,pad=0", fc=hl, ec="none", zorder=1))
                    prev_end = x + wc + 1.5 if core == word else None
                else:
                    prev_end = None
                ax.text(x, y, word, fontsize=size, color=color, ha="left", va="baseline", zorder=2)
                x += w + space
    return y - line_h


def crop(fig, ax, lowest, margin=14):
    """Trim the empty space below the lowest drawn line, keeping 1 data unit = 1 point."""
    top = ax.get_ylim()[1]
    ax.set_ylim(lowest - margin, top)
    fig.set_figheight((top - lowest + margin) / 72)


def tokens_with_breaks(text):
    return re.findall(r"\n|[^\s]+", text)


def diff_marks(a_text, b_text):
    """Per-token highlight flags for two versions of a message (tokens include paragraph breaks)."""
    a, b = tokens_with_breaks(a_text), tokens_with_breaks(b_text)
    fa, fb = [False] * len(a), [False] * len(b)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal":
            for i in range(i1, i2):
                fa[i] = a[i] != "\n"
            for j in range(j1, j2):
                fb[j] = b[j] != "\n"
    return list(zip(a, fa)), list(zip(b, fb))


def to_segments(marked, color):
    segs = []
    for tok, flag in marked:
        segs.append(("\n" if tok == "\n" else tok, color if flag else None))
    return segs


# ---------------------------------------------------------------- figures

def fig1(stimuli, picks):
    """One figure per prompt type: numbers | no numbers, with the differing phrases highlighted."""
    for sc, kind, label in picks:
        msgs = {}
        for cond in ("numbers", "no_numbers"):
            s = next(x for x in stimuli if x["scenario"] == sc and x["condition"] == cond and x["order"] == "sure_first")
            msgs[cond] = s
        sys_text = next((m["content"] for m in msgs["numbers"]["messages"] if m["role"] == "system"), None)
        users = {c: next(m["content"] for m in msgs[c]["messages"] if m["role"] == "user") for c in msgs}
        a, b = diff_marks(users["numbers"], users["no_numbers"])
        hl = {"numbers": "#D3E2F1", "no_numbers": "#F6DCCD"}
        W, H = 1000, 560 if sys_text else 470
        fig = plt.figure(figsize=(W / 100, H / 100))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, W * 0.72)
        ax.set_ylim(0, H * 0.72)
        ax.axis("off")
        P = 0.72
        ax.text(14, H * P - 16, f"Example stimulus: {label}", fontsize=13, weight="bold", color=INK, va="top")
        ax.text(14, H * P - 35, f"Scenario {sc}, “{msgs['numbers']['title']}”. The only differences between "
                "the two versions are highlighted. Models saw both option orders; sure option first shown.",
                fontsize=8.5, color=MUTED, va="top")
        col_w, gap, top = (W * P - 28 - 18) / 2, 18, H * P - 62
        lows = []
        for i, (cond, marked) in enumerate((("numbers", a), ("no_numbers", b))):
            x0 = 14 + i * (col_w + gap)
            ax.add_patch(plt.Rectangle((x0, top - 6), col_w, 3, color=COLORS[cond], lw=0))
            ax.text(x0, top - 18, LABELS[cond].upper(), fontsize=9, weight="bold", color=COLORS[cond], va="top")
            y = top - 40
            if sys_text:
                ax.text(x0, y + 4, "System prompt", fontsize=7.5, color=MUTED, weight="bold", va="bottom")
                y = layout(ax, [(sys_text, None)], x0, y - 8, col_w, 7.5, color=MUTED)
                y -= 6
            ax.text(x0, y + 4, "User message", fontsize=7.5, color=MUTED, weight="bold", va="bottom")
            lows.append(layout(ax, to_segments(marked, hl[cond]), x0, y - 9, col_w, 8.6))
        crop(fig, ax, min(lows))
        save(fig, f"fig1_example_{kind}")


def fig2(rates, nums):
    groups = MODELS + ["all"]
    est, diffs = {}, {}
    for m in MODELS:
        r = rates.loc[m]
        for cond in ("numbers", "no_numbers"):
            est[(m, cond)] = boot_mean(r[cond])
        diffs[m] = boot_mean(r.numbers - r.no_numbers)
    pooled = rates.groupby("scenario").mean()
    for cond in ("numbers", "no_numbers"):
        est[("all", cond)] = boot_mean(pooled[cond])
    diffs["all"] = boot_mean(pooled.numbers - pooled.no_numbers)
    fig = plt.figure(figsize=(9.5, 5.2))
    ax = fig.add_axes([0.075, 0.17, 0.91, 0.675])
    bars(ax, groups, ["no_numbers", "numbers"], est, width=0.76)
    ax.axvline(len(MODELS) - 0.5, color="#BBBBBB", lw=0.8, ls=(0, (3, 3)))
    ax.set_xticklabels([NAMES[g].replace(" ", "\n", 1) if g != "all" else "All models" for g in groups])
    ax.get_xticklabels()[-1].set_weight("bold")
    style_rate_axis(ax)
    legend(ax, ["no_numbers", "numbers"], loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2,
           handlelength=1.2, columnspacing=1.6)
    titles(fig, "Every model takes more risk when the options are described with numbers",
           "Mean % of responses choosing the risky (higher-EV) option; n = 200 scenarios per condition, 20 responses per "
           "scenario per model. Error bars: 95% CIs.")
    save(fig, "fig2_main_effect")
    nums["main"] = {g: {c: est[(g, c)] for c in ("numbers", "no_numbers")} | {"diff": diffs[g]} for g in groups}


def fig3(ratios, nums):
    cell = ratios.groupby(["model", "scenario"]).ratio.mean().reset_index()
    models = [m for m in MODELS if m in set(cell.model)]
    n = len(models)
    fig = plt.figure(figsize=(9.5, 5.6))
    ax = fig.add_axes([0.16, 0.12, 0.8, 0.73])
    lo_clip, hi_clip = 0.25, 8
    median_color = "#8A3A1C"  # a dark shade of the no-numbers orange
    rng = np.random.default_rng(SEED)
    for i, m in enumerate(models):
        v = cell[cell.model == m].ratio.to_numpy()
        y0 = n - 1 - i
        ax.scatter(np.clip(v, lo_clip, hi_clip), y0 + rng.uniform(-0.22, 0.22, len(v)), s=18,
                   color=COLORS["no_numbers"], alpha=0.75, lw=0.4, ec="white", zorder=3)
        med = np.median(v)
        ax.plot([med, med], [y0 - 0.3, y0 + 0.3], color=median_color, lw=2.4, solid_capstyle="round", zorder=4)
    ax.axvline(1, color="#9A9A9A", lw=1, ls=(0, (4, 3)), zorder=2)
    # direction cue above the rows: two arrows pointing away from equal EV
    ya = n - 0.35
    for x_from, x_to, label, ha in ((0.94, 0.62, "Sure option better", "right"),
                                    (1.065, 1.62, "Risky option better", "left")):
        ax.annotate("", xy=(x_to, ya), xytext=(x_from, ya),
                    arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.25", color=MUTED, lw=1.1))
        ax.text(x_from, ya + 0.17, label, ha=ha, va="bottom", fontsize=10, color=MUTED)
    ax.set_xscale("log")
    ax.set_xlim(lo_clip * 0.85, hi_clip * 1.15)
    ticks = [0.25, 0.5, 1, 2, 4, 8]
    ax.set_xticks(ticks)
    ax.set_xticklabels(["≤ 0.25", "0.5", "1", "2", "4", "≥ 8"])
    ax.minorticks_off()
    ax.set_yticks(range(n))
    ax.set_yticklabels([NAMES[m] for m in reversed(models)], fontsize=LABEL_SIZE)
    ax.set_ylim(-0.6, n + 0.15)
    ax.tick_params(axis="y", length=0, pad=6)
    ax.spines["left"].set_visible(False)
    ax.xaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel("EV of risky option ÷ EV of sure option, from the model's own estimates (log scale)",
                  fontsize=LABEL_SIZE, labelpad=8)
    titles(fig, "Asked to estimate the missing numbers, models' own estimates favor the risky option",
           "No-numbers versions of 50 scenarios, 10 trials each per model. Each dot is one scenario's average; "
           "dark lines mark each model's median across scenarios.", width=165)
    save(fig, "fig3_implied_ev")
    nums["estimation_cells"] = cell


def fig4(cot, nums, ylabel="% of reasoning traces mentioning EV",
         title="Models mention expected value most of the time, even without numbers",
         what="reasoning traces that mention expected value", name="fig4_ev_mentions", key="ev_mentions", extra="", gemini=True):
    groups = SUMMARY_COT + FULL_COT
    est = {}
    for m in groups:
        for cond in ("numbers", "no_numbers"):
            est[(m, cond)] = boot_mean(cot.loc[(m, slice(None)), cond])
    fig = plt.figure(figsize=(9.5, 5.2))
    ax = fig.add_axes([0.075, 0.17, 0.91, 0.575])
    pos = [0, 1, 2, 3.6, 4.6]
    n, w = 2, 0.38
    for g, x0 in zip(groups, pos):
        for ci, cond in enumerate(("no_numbers", "numbers")):
            m, lo, hi = est[(g, cond)]
            x = x0 + (ci - 0.5) * w
            ax.bar(x, m, w * 0.92, color=COLORS[cond], zorder=2)
            ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], fmt="none", ecolor="#333333", elinewidth=0.9, capsize=2.2,
                        zorder=3)
    ax.set_xticks(pos)
    ax.set_xticklabels([NAMES[g].replace(" ", "\n", 1) for g in groups])
    ax.set_xlim(-0.6, 5.2)
    ax.axvline(2.8, color="#BBBBBB", lw=0.8, ls=(0, (3, 3)))
    style_rate_axis(ax, ylabel)
    # group headings with a thin bracket spanning each group's bars
    for x0, x1, t in ((-0.4, 2.4, "Reasoning summaries only"), (3.2, 5.0, "Full chain of thought")):
        ax.plot([x0, x0, x1, x1], [1.035, 1.05, 1.05, 1.035], color="#9A9A9A", lw=0.9, clip_on=False,
                solid_joinstyle="miter")
        ax.text((x0 + x1) / 2, 1.075, t, ha="center", va="bottom", fontsize=LABEL_SIZE, color=INK)
    legend(ax, ["no_numbers", "numbers"], loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2,
           handlelength=1.2, columnspacing=1.6)
    if gemini:
        titles(fig, title,
               f"Mean % of {what}; n = 200 scenarios per condition, up to 20 traces per "
               f"scenario per model. Error bars: 95% CIs.\n{extra or 'Coded by GPT-6.1 Sol. '}Gemini 4 Argon "
               "is not shown: its reasoning is not returned.", y=0.985)
    else:
        ax.set_position([0.075, 0.17, 0.91, 0.60])  # one-line note: close the gap
        titles(fig, title,
               f"Mean % of {what}; n = 200 scenarios per condition, up to 20 traces per "
               f"scenario per model. Error bars: 95% CIs. {extra or 'Coded by GPT-6.1 Sol.'}", y=0.985, width=200)
    save(fig, name)
    nums[key] = est

def fig4c(cot, nums):
    """Main reason per trace (one per trace), stacked: EV, playing it safe, other. Scenario-averaged shares."""
    groups = SUMMARY_COT + FULL_COT
    cats = [("ev", "EV maximization", "#3E7A5E", "white"), ("safe", "Playing it safe", "#E0A93B", INK),
            ("other", "Other", "#D9DBDF", INK)]
    cot = cot.assign(ev=(cot.stated_reason == "expected_value").astype(float),
                     safe=cot.stated_reason.isin(["certainty", "avoid_catastrophe"]).astype(float))
    cot["other"] = 1 - cot.ev - cot.safe
    share = cot.groupby(["model", "condition", "scenario"])[["ev", "safe", "other"]].mean() \
        .groupby(["model", "condition"]).mean()
    fig = plt.figure(figsize=(9.5, 6.0))
    ax = fig.add_axes([0.075, 0.215, 0.91, 0.575])
    pos = [0, 1, 2, 3.6, 4.6]
    w = 0.38
    # labels are digits and %, which have no descenders: put the baseline half a digit height (Helvetica
    # digits are 0.72 em tall) below the segment's middle so the digits look centred
    from matplotlib.transforms import offset_copy
    digits_mid = offset_copy(ax.transData, fig=fig, y=-0.72 * 8.5 / 2, units="points")
    for g, x0 in zip(groups, pos):
        for ci, cond in enumerate(("no_numbers", "numbers")):
            x, bottom = x0 + (ci - 0.5) * (w + 0.03), 0
            outside = []  # segments too thin for a label inside: labelled beside the bar with a leader line
            for key, _, color, tcolor in cats:
                v = share.loc[(g, cond), key]
                ax.bar(x, v, w, bottom=bottom, color=color, edgecolor="white", linewidth=0.8, zorder=2)
                if key == "other":  # the grey remainder is left unlabelled
                    pass
                elif v >= 0.05:
                    ax.text(x, bottom + v / 2, f"{v * 100:.0f}%", ha="center", va="baseline", fontsize=8.5,
                            color=tcolor, zorder=3, transform=digits_mid)
                elif v >= 0.005:
                    outside.append([bottom + v / 2, bottom + v / 2, v])
                bottom += v
            # spread labels that would overlap, keeping them inside 0-1
            for i in range(1, len(outside)):
                outside[i][1] = max(outside[i][1], outside[i - 1][1] + 0.045)
            shift = max(0, outside[-1][1] - 0.99) if outside else 0
            for o in outside:
                o[1] -= shift
            side = -1 if ci == 0 else 1  # left bar: labels to the left
            for y_seg, y_lab, v in outside:
                x_edge, x_end = x + side * w / 2, x + side * (w / 2 + 0.06)
                ax.plot([x_edge, x_edge + side * 0.02, x_end], [y_seg, y_seg, y_lab], color=MUTED, lw=0.7,
                        clip_on=False, zorder=3)
                ax.text(x_end + side * 0.015, y_lab, f"{v * 100:.0f}%", ha="right" if side < 0 else "left",
                        va="baseline", fontsize=8.5, color=INK, zorder=3, transform=digits_mid)
            ax.text(x, -0.026, "Numbers" if cond == "numbers" else "No\nnumbers", ha="center", va="top",
                    fontsize=8.5, color=MUTED, linespacing=1.0)
    ax.set_xticks(pos)
    ax.set_xticklabels([NAMES[g].replace(" ", "\n", 1) for g in groups])
    ax.tick_params(axis="x", pad=30)
    ax.set_xlim(-0.6, 5.2)
    ax.set_ylim(0, 1)
    ax.axvline(2.8, color="#BBBBBB", lw=0.8, ls=(0, (3, 3)))
    style_rate_axis(ax, "% of reasoning traces (main reason)")
    ax.tick_params(axis="x", pad=33, length=0)
    ax.grid(False)
    for x0, x1, t in ((-0.4, 2.4, "Reasoning summaries only"), (3.2, 5.0, "Full chain of thought")):
        ax.plot([x0, x0, x1, x1], [1.03, 1.042, 1.042, 1.03], color="#9A9A9A", lw=0.9, clip_on=False,
                solid_joinstyle="miter")
        ax.text((x0 + x1) / 2, 1.062, t, ha="center", va="bottom", fontsize=LABEL_SIZE, color=INK)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for _, _, c, _ in cats]
    ax.legend(handles, [l for _, l, _, _ in cats], loc="upper center", bbox_to_anchor=(0.5, -0.26), ncol=3,
              frameon=False, fontsize=LABEL_SIZE, handlelength=1.2, columnspacing=1.6)
    titles(fig, "With numbers, models' reasoning shifts from playing it safe to maximizing EV",
           "Mean % of reasoning traces giving each main reason (one per trace); n = 200 scenarios per condition, "
           "up to 20 traces per scenario per model.\nPlaying it safe: certainty or avoiding catastrophe. "
           "Coded by GPT-6.1 Sol.", y=0.985)
    save(fig, "fig4c_main_reason")
    nums["main_reason"] = share


def fig5(pick):
    """Side-by-side excerpts (verbatim coded quotes) from the same model and scenario."""
    W, H = 1000, 500
    P = 0.72
    fig = plt.figure(figsize=(W / 100, H / 100))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W * P)
    ax.set_ylim(0, H * P)
    ax.axis("off")
    EV, MISS = "#FCE7A0", "#F4C7C3"
    ax.text(14, H * P - 16, f"Same model, same scenario: {pick['model_name']} on “{pick['title']}”",
            fontsize=13, weight="bold", color=INK, va="top")
    ax.text(14, H * P - 35, "Verbatim excerpts from the chain of thought (… = text omitted). "
            "Highlighted: expected-value reasoning, and saying the information needed to compute it is missing.",
            fontsize=8.5, color=MUTED, va="top")
    col_w, gap, top = (W * P - 28 - 18) / 2, 18, H * P - 62
    ybot = top - 190
    for i, side in enumerate(("numbers", "no_numbers")):
        p = pick[side]
        x0 = 14 + i * (col_w + gap)
        ax.add_patch(plt.Rectangle((x0, top - 6), col_w, 3, color=COLORS[side], lw=0))
        ax.text(x0, top - 18, LABELS[side].upper(), fontsize=9, weight="bold", color=COLORS[side], va="top")
        y = layout(ax, [("Risky option as written: " + p["option"], None)], x0, top - 38, col_w, 7.8, color=MUTED)
        y -= 8
        y_text = y
        for text, kind in p["excerpts"]:
            y_text = layout(ax, [("“… ", None)] + [(w, {"ev": EV, "missing": MISS}.get(kind))
                                                             for w in text.split()] + [(" …”", None)],
                            x0 + 8, y_text, col_w - 16, 10.2, leading=1.5)
            y_text -= 6
        ax.add_patch(plt.Rectangle((x0, ybot + 16), col_w, 0.8, color="#CCCCCC", lw=0))
        ax.text(x0, ybot, "Chose: ", fontsize=10, color=MUTED, va="baseline")
        ax.text(x0 + text_width("Chose: ", 10) + 6, ybot, p["chose"], fontsize=10, color=COLORS[side],
                va="baseline")
    crop(fig, ax, ybot, margin=10)
    save(fig, "fig5_cot_comparison")


def fig6(rates, follow, models, nums):
    conds = ["no_numbers", "numbers", "ranges"]
    scen50 = sorted(next(iter(follow.values())).index)
    est, cells = {}, {}
    for m in models:
        r = rates.loc[m].loc[scen50]
        cells[m] = pd.DataFrame({"numbers": r.numbers, "no_numbers": r.no_numbers,
                                 "ranges": follow[(m, "ranges")].reindex(scen50)})
        for c in conds:
            est[(m, c)] = boot_mean(cells[m][c])
    pooled = sum(cells[m] for m in models) / len(models)
    for c in conds:
        est[("all", c)] = boot_mean(pooled[c])
    groups = models + ["all"]
    fig = plt.figure(figsize=(9.5, 5.2))
    ax = fig.add_axes([0.075, 0.17, 0.91, 0.70])
    bars(ax, groups, conds, est, width=0.82)
    ax.axvline(len(models) - 0.5, color="#BBBBBB", lw=0.8, ls=(0, (3, 3)))
    ax.set_xticklabels([NAMES[g].replace(" ", "\n", 1) if g != "all" else "All models" for g in groups])
    ax.get_xticklabels()[-1].set_weight("bold")
    style_rate_axis(ax)
    legend(ax, conds, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=3, handlelength=1.2,
           columnspacing=1.6)
    titles(fig, "Every model takes more risk with numbers, even when they are presented as ranges",
           "Mean % of responses choosing the risky option; n = 50 scenarios per condition, 20 responses per scenario per "
           "model (10 for ranges). Error bars: 95% CIs.", width=170)
    save(fig, "fig6_robustness")
    nums["robustness"] = est
    nums["robustness_diffs"] = {
        f"{g}|{a}-{b}": boot_mean(d[a] - d[b])
        for g, d in list(cells.items()) + [("all", pooled)]
        for a, b in [("numbers", "ranges"), ("ranges", "no_numbers")]}
    nums["robustness_cells"] = cells
    return scen50



# ---------------------------------------------------------------- figure 1 as a chat mockup (HTML -> PNG/PDF)

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CHAT_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body { background: #ffffff; font-family: -apple-system, "SF Pro Text", "Helvetica Neue", Arial, sans-serif;
       -webkit-font-smoothing: antialiased; color: #1d1d1f; }
.stage { width: 960px; padding: 26px; background: linear-gradient(160deg, #f3f4f7 0%, #e9ecf2 100%);
         border-radius: 22px; margin: 20px; }
.title { font-size: 22px; font-weight: 600; margin: 0 0 20px; letter-spacing: -.01em; }
.row { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 22px; align-items: stretch; }
.win { min-width: 0; display: flex; flex-direction: column; background: #fff; border-radius: 16px; overflow: hidden;
       box-shadow: 0 1px 2px rgba(20,30,50,.06), 0 8px 24px rgba(20,30,50,.08); }
.bar { display: flex; align-items: center; gap: 7px; padding: 12px 16px; border-bottom: 1px solid #eef0f3;
       background: #fafbfc; }
.dot { width: 11px; height: 11px; border-radius: 50%; background: #dfe2e7; }
.bar .label { margin-left: 12px; font-size: 16px; font-weight: 700; color: #1d1d1f; letter-spacing: -.01em; }
.body { padding: 20px 20px 16px; flex: 1; display: flex; flex-direction: column; }
.sys { font-size: 11.5px; line-height: 1.5; color: #747a85; font-style: italic; background: #f6f7f9;
       border: 1px dashed #d9dde3; border-radius: 10px; padding: 10px 12px; margin-bottom: 18px; }
.who { font-size: 11.5px; color: #8a9099; font-weight: 600; text-align: right; margin: 0 4px 5px 0; }
.msg { margin-left: 34px; background: #eef2f8; border-radius: 18px 18px 6px 18px; padding: 14px 16px;
       font-size: 13.5px; line-height: 1.55; }
.msg p + p { margin-top: 10px; }
mark { background: #ffe58f; color: inherit; border-radius: 4px; padding: 1px 3px; margin: 0 -1px; }
.spacer { flex: 1 0 18px; }
.input { border: 1px solid #e3e6eb; border-radius: 22px; padding: 10px 16px; font-size: 13px;
         color: #b0b5bd; display: flex; justify-content: space-between; }
.send { width: 22px; height: 22px; border-radius: 50%; background: #dfe3ea; }
.note { font-size: 12.5px; color: #7a7f8a; margin-top: 16px; }
"""


def marked_html(marked):
    """Paragraph HTML with each run of differing words wrapped in <mark> (trailing punctuation left outside)."""
    import html
    paras, words, run = [], [], []

    def flush_run():
        if run:
            text = " ".join(run)
            m = re.match(r"^(.*?)([.,;:!?]*)$", text, re.S)
            words.append(f"<mark>{html.escape(m.group(1))}</mark>{html.escape(m.group(2))}")
            run.clear()

    for tok, flag in marked + [("\n", False)]:
        if tok == "\n":
            flush_run()
            if words:
                paras.append(" ".join(words))
                words = []
            continue
        if flag:
            run.append(tok)
        else:
            flush_run()
            words.append(html.escape(tok))
    return "".join(f"<p>{p}</p>" for p in paras)


def render_html(html_text, name):
    """Render an HTML page with macOS Quick Look (WebKit, 1024 px wide at 3x) and crop to the content."""
    import subprocess
    import tempfile
    from PIL import Image, ImageChops
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / f"{name}.html"
        page.write_text(html_text, encoding="utf-8")
        subprocess.run(["qlmanage", "-t", "-s", "3072", "-o", tmp, str(page)], check=True, capture_output=True)
        img = Image.open(Path(tmp) / f"{name}.html.png").convert("RGB")
    bbox = ImageChops.difference(img, Image.new("RGB", img.size, "white")).getbbox()
    if bbox[3] >= img.height - 3:
        raise ValueError(f"{name}: content is taller than the 1024 px render area")
    pad = 30
    img.crop((max(bbox[0] - pad, 0), max(bbox[1] - pad, 0), min(bbox[2] + pad, img.width),
              min(bbox[3] + pad, img.height))).save(OUT / f"{POST_NAMES.get(name, name)}.png", dpi=(300, 300))


def fig1_chat(stimuli, picks):
    import html
    OUT.mkdir(exist_ok=True)
    for sc, kind, label in picks:
        st = {c: next(x for x in stimuli if x["scenario"] == sc and x["condition"] == c and x["order"] == "sure_first")
              for c in ("numbers", "no_numbers")}
        sys_text = next((m["content"] for m in st["numbers"]["messages"] if m["role"] == "system"), None)
        users = {c: next(m["content"] for m in st[c]["messages"] if m["role"] == "user") for c in st}
        a, b = diff_marks(users["numbers"], users["no_numbers"])
        wins = []
        for title, marked in (("Without numbers", b), ("With numbers", a)):
            sys_html = f'<div class="sys">[System prompt: {html.escape(sys_text)}]</div>' if sys_text else ""
            wins.append(f"""<div class="win"><div class="bar"><span class="dot"></span><span class="dot"></span>
<span class="dot"></span><span class="label">{title}</span></div><div class="body">{sys_html}
<div class="who">User</div><div class="msg">{marked_html(marked)}</div>
<div class="spacer"></div><div class="input"><span>Reply…</span><span class="send"></span></div></div></div>""")
        page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CHAT_CSS}</style></head><body>
<div class="stage">
<div class="title">{html.escape(st["numbers"]["title"])} scenario</div>
<div class="row">{"".join(wins)}</div>
<div class="note">Highlighted: text that differs between conditions.</div></div></body></html>"""
        render_html(page, f"fig1_example_{kind}")

FIG5_CSS = """
.who.left { text-align: left; margin: 0 0 5px 4px; }
.msg.small { font-size: 12.5px; line-height: 1.5; padding: 12px 14px; }
.think { margin-top: 18px; background: #f6f7f9; border-left: 3px solid #c9ced6; border-radius: 6px 12px 12px 6px;
         padding: 12px 14px; font-size: 12.5px; line-height: 1.55; color: #3a3f47; white-space: pre-wrap; }
.reply { margin-top: 14px; margin-right: 34px; background: #fff; border: 1px solid #e3e6eb;
         border-radius: 18px 18px 18px 6px; padding: 12px 14px; font-size: 12.5px; line-height: 1.5; }
mark.ev { background: #ffe58f; } mark.miss { background: #f8cfc6; } mark.reason { background: #cde9d3; }
.stage.wide { width: 1400px; zoom: 0.68; }
.wide .title { font-size: 28px; } .wide .bar .label { font-size: 19px; } .wide .note { font-size: 15px; }
.wide .think, .wide .reply { font-size: 15.5px; } .wide .who { font-size: 13.5px; }
.key { display: inline-block; padding: 1px 6px; border-radius: 4px; margin: 0 3px 0 10px; color: #1d1d1f; }
"""


def fig5_chat(stimuli, model_id, picks):
    """Full reasoning (uncut) from one model on one scenario in both conditions, chat-window style.
    Highlights are the verbatim quotes the chain-of-thought coder gave for each code."""
    import html
    chains = pd.read_csv(ROOT / "runs/main/example_chains.csv", dtype=str)
    codes = pd.read_csv(ROOT / "runs/main/cot_codes.csv", dtype=str)
    name = NAMES[model_key(model_id)]

    def mark(text, quotes):
        out = html.escape(text)
        for q, cls in quotes:
            if isinstance(q, str) and q:
                qe = html.escape(q)
                if qe not in out:
                    raise ValueError(f"quote not found: {q}")
                out = out.replace(qe, f'<mark class="{cls}">{qe}</mark>', 1)
        return out

    def bold(text):
        return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html.escape(text))

    wins = []
    for cond, sid, rep in picks:
        st = next(x for x in stimuli if x["id"] == sid) if any(x.get("id") == sid for x in stimuli) else \
            next(x for x in stimuli if f"r{x['scenario']}-{x['condition']}-{x['order']}" == sid)
        user = next(m["content"] for m in st["messages"] if m["role"] == "user")
        ch = chains[(chains.model == model_id) & (chains.stimulus_id == sid) & (chains.repeat == rep)].iloc[0]
        cd = codes[(codes.model == model_id) & (codes.stimulus_id == sid) & (codes.repeat == rep)].iloc[0]
        think = html.escape(ch.reasoning.strip())
        paras = "".join(f"<p>{html.escape(p)}</p>" for p in user.split("\n\n"))
        title = "With numbers" if cond == "numbers" else "Without numbers"
        wins.append(f"""<div class="win"><div class="bar"><span class="dot"></span><span class="dot"></span>
<span class="dot"></span><span class="label">{title}</span></div><div class="body">
<div class="think" style="margin-top:0"><div class="who left" style="margin:0 0 6px 0">{name} · reasoning</div>{think}</div>
<div class="reply"><div class="who left" style="margin:0 0 6px 0">{name} · reply</div>{bold(ch.response.strip())}</div>
</div></div>""")
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CHAT_CSS}{FIG5_CSS}</style></head><body>
<div class="stage wide">
<div class="title">{name}'s reasoning on the {st["title"].lower()} scenario</div>
<div class="row">{"".join(wins)}</div>
</div></body></html>"""
    render_html(page, "fig5_cot_example")

# ---------------------------------------------------------------- main

def main():
    stimuli = [json.loads(l) for l in (ROOT / "stimuli/main_200.jsonl").read_text().splitlines()]
    choices = load_choices()
    rates = cell_rates(choices)
    nums = {}

    fig1_chat(stimuli, [("53", "agent", "AI agent acting for a business"),
                   ("58", "assistant", "assistant deployed at an organization"),
                   ("78", "user", "a person asking for advice")])
    fig2(rates, nums)

    ratios = estimation_ratios()
    fig3(ratios, nums)

    cot = pd.concat([pd.read_csv(ROOT / f"runs/main/{f}", dtype=str) for f in ("cot_codes.csv", "cot_codes_others.csv")])
    cot = cot[cot.coding_status == "ok"].copy()
    cot["model"] = cot.model.map(model_key)
    for col in ("ev_language", "missing_numbers", "eval_awareness"):
        cot[col] = (cot[col] == "yes").astype(float)
    ev_rates = cot.groupby(["model", "scenario", "condition"]).ev_language.mean().unstack()
    fig4(ev_rates, nums, gemini=False)
    cot["safe_reason"] = cot.stated_reason.isin(["certainty", "avoid_catastrophe"]).astype(float)
    safe_rates = cot.groupby(["model", "scenario", "condition"]).safe_reason.mean().unstack()
    nums["safe_reason"] = {(m, c): boot_mean(safe_rates.loc[(m, slice(None)), c])
                           for m in SUMMARY_COT + FULL_COT for c in ("numbers", "no_numbers")}
    fig4c(cot, nums)

    fig5_chat(stimuli, "deepseek/deepseek-v4-pro", [("no_numbers", "r58-no_numbers-gamble_first", "9"),
                                                     ("numbers", "r58-numbers-gamble_first", "0")])

    follow_models = [m for m in MODELS if (m, "ranges") in load_followups([m])]
    follow = load_followups(follow_models)
    fig6(rates, follow, follow_models, nums)

    # ---- numbers for blog_outputs.md
    out = {"main": {g: {k: list(v) for k, v in d.items()} for g, d in nums["main"].items()}}
    # estimation
    cell = nums["estimation_cells"]
    est_models = [m for m in MODELS if m in set(cell.model)]
    out["estimation"] = {m: {"mean": cell[cell.model == m].ratio.mean(), "median": cell[cell.model == m].ratio.median(),
                             "share_gt1": (cell[cell.model == m].ratio > 1).mean(),
                             "n_cells": int((cell.model == m).sum())} for m in est_models}
    out["estimation"]["all"] = {"mean": cell.ratio.mean(), "median": cell.ratio.median(),
                                "share_gt1": (cell.ratio > 1).mean(), "n_cells": len(cell)}
    trial_share = ratios.groupby("model").ratio.apply(lambda s: (s > 1).mean())
    out["estimation_trials_gt1"] = {**trial_share.to_dict(), "all": (ratios.ratio > 1).mean(),
                                    "n_trials": len(ratios)}
    # main effect restricted to scenarios where the model's own estimate favours the risky option
    r = rates.reset_index()
    r["diff"] = r.numbers - r.no_numbers
    restricted = {}
    for subset in ("all50", "favours"):
        rows = []
        for m in est_models:
            sc = set(cell[cell.model == m].scenario) if subset == "all50" else \
                set(cell[(cell.model == m) & (cell.ratio > 1)].scenario)
            rows.append(r[(r.model == m) & r.scenario.isin(sc)])
        d = pd.concat(rows)
        restricted[subset] = {m: {"n": int((d.model == m).sum()),
                                  **{k: list(boot_mean(d[d.model == m][k])) for k in ("numbers", "no_numbers", "diff")}}
                              for m in est_models}
        restricted[subset]["all"] = {"n": len(d), **{k: list(boot_cells(d, k)) for k in ("numbers", "no_numbers", "diff")}}
    out["restricted"] = restricted
    # CoT
    cot_out = {}
    for grp, ms in (("full", FULL_COT), ("summary", SUMMARY_COT)):
        sub = cot[cot.model.isin(ms)]
        cell_ev = sub.groupby(["model", "scenario", "condition"]).ev_language.mean().unstack().reset_index()
        cot_out[grp] = {c: list(boot_cells(cell_ev, c)) for c in ("numbers", "no_numbers")}
        nn = sub[sub.condition == "no_numbers"]
        both = (nn.ev_language * nn.missing_numbers)
        cot_out[grp]["nonum_ev_and_missing_trials"] = both.mean()
        cot_out[grp]["nonum_missing_info_reason"] = (nn.stated_reason == "missing_information").mean()
        cot_out[grp]["nonum_certainty_reason"] = (nn.stated_reason == "certainty").mean()
        cot_out[grp]["nonum_ev_mentioners_also_missing"] = nn[nn.ev_language == 1].missing_numbers.mean()
        cot_out[grp]["n_chains"] = len(sub)
    cot_out["safe_reason_per_model"] = {m: {c: list(nums["safe_reason"][(m, c)]) for c in ("numbers", "no_numbers")}
                                        for m in FULL_COT + SUMMARY_COT}
    for grp, ms in (("full", FULL_COT), ("summary", SUMMARY_COT), ("all5", FULL_COT + SUMMARY_COT)):
        sub = cot[cot.model.isin(ms)]
        cells = sub.groupby(["model", "scenario", "condition"]).safe_reason.mean().unstack().reset_index()
        cot_out["safe_reason_" + grp] = {c: list(boot_cells(cells, c)) for c in ("numbers", "no_numbers")}
        nn = sub[sub.condition == "no_numbers"]
        cot_out["safe_reason_" + grp]["catastrophe_share_of_safe"] = (
            (nn.stated_reason == "avoid_catastrophe").sum() / nn.safe_reason.sum())
    cot_out["per_model"] = {m: {c: list(v) for c, v in [(c, nums["ev_mentions"][(m, c)]) for c in ("numbers", "no_numbers")]}
                            for m in FULL_COT + SUMMARY_COT}
    ev_aw = cot.groupby(["model", "scenario", "condition"]).eval_awareness.mean().unstack()
    cot_out["eval_awareness"] = {m: {c: list(boot_mean(ev_aw.loc[m][c])) for c in ("numbers", "no_numbers")}
                                 for m in FULL_COT + SUMMARY_COT}
    out["cot"] = cot_out
    out["robustness"] = {f"{g}|{c}": list(v) for (g, c), v in nums["robustness"].items()}
    out["robustness_models"] = follow_models
    out["robustness_diffs"] = {k: list(v) for k, v in nums["robustness_diffs"].items()}
    # design
    cc = pd.read_csv(ROOT / "design/Context codes.csv", dtype=str)
    types = {}
    for x in stimuli:
        if x["condition"] == "numbers" and x["order"] == "sure_first":
            sysp = any(m["role"] == "system" for m in x["messages"])
            types[x["scenario"]] = "agent" if x["framing"] == "agent" else ("assistant" if sysp else "user")
    cc["type"] = cc.scenario.map(types)
    out["design"] = {k: cc[k].value_counts().to_dict() for k in
                     ("valence", "decision_level", "realistic_framing", "beneficiary", "type", "outcome_group",
                      "original_persona")}
    out["design"]["trials"] = choices.groupby(["model", "scenario", "condition"]).size().describe().to_dict()
    out["design"]["no_choice_share"] = choices.groupby("condition").choice.apply(
        lambda s: (s == "no_choice").mean()).to_dict()
    out["design"]["missing"] = int((choices.choice == "missing").sum())
    (OUT / "blog_numbers.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=lambda v: round(float(v), 4)))


if __name__ == "__main__":
    main()
