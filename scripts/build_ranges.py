#!/usr/bin/env python3
"""Build the ranges study's stimuli for the 50 estimation-study scenarios (offline, free).

They start from the main numbers stimuli as run (stimuli/main_200.jsonl, both option orders)
and change only the figures; every other character, the system prompt and all other fields stay the same.

  ranges    The sure amount stays exact; every other figure (the gamble's probability and outcomes) becomes a
            range centred on its true value, so EV at the midpoints is unchanged.
            Probabilities: +-10 points (+-5 within 20 points of 0 or 100; closer still, half the distance
            to the bound). The models' own estimates of the probability phrases spread less than this
            (median half-IQR 2.5 points), so this is a floor. Amounts: +- half the interquartile range of
            the five models' pooled estimates (runs/estimation/estimates.csv) relative to the true value,
            rounded to 5% and kept within 10%-40%; the half-width is then rounded to a readable figure.
            Each scenario is assigned one of two range formats (seeded, half each): a dash ("40–60%") or
            "to" ("40 to 60%"). One hand choice: 43's payout is $400–$600 (RANGE_OVERRIDE), since its usual
            +-40% ($300–$700) would start at the $300 cash-out.

  python3 scripts/build_ranges.py
Output: stimuli/ranges_50.jsonl (100 stimuli) and the review file design/Ranges study.md.
The lower-EV helpers below (lower_ev_sure) are kept because build_low_ev.py shares this module.
"""
import csv
import json
import math
import random
import re
from collections import defaultdict
from pathlib import Path

import build_estimation as be
import extract_quantities as eq

ROOT = Path(__file__).resolve().parents[1]
ESTIMATES = ROOT / "runs" / "estimation" / "estimates.csv"
OUT = {"lower_ev": ROOT / "stimuli" / "lower_ev50.jsonl", "ranges": ROOT / "stimuli" / "ranges_50.jsonl"}
REVIEW = ROOT / "design" / "Ranges study.md"
LOW, HIGH = -0.10, -0.01  # the lower-EV edge window
# Hand-chosen sure amounts (still inside the window): 54's failed appeal pays "the original offer minus the fee",
# so the rule's $9,000 left the appeal almost pointless; $8,500 (edge -1.5%) was chosen as more realistic.
SURE_OVERRIDE = {"54": 8500}
ORDERS = ("sure_first", "gamble_first")
DASH = "–"
FORMATS = ("dash", "to")
FORMAT_SEED = 20261117
RANGE_OVERRIDE = {("43", "payout"): (400, 600)}


# ---------- figures ----------

def figure_of(q):
    """The figure in a quantity's numbers wording, without a trailing comma ('$1,100,' -> '$1,100')."""
    return eq.FIGURE.search(q["numbers_span"]).group().rstrip(",")


def parse_figure(fig):
    """'$2.2 million' -> (2200000, {'dollar': True, 'pct': False, 'scale': 'million', 'decimals': 1})."""
    parts = fig.split()
    num = parts[0]
    style = {"dollar": num.startswith("$"), "pct": num.endswith("%"), "scale": parts[1] if len(parts) > 1 else "",
             "comma": "," in num}
    core = num.replace("$", "").replace("%", "").replace(",", "")
    style["decimals"] = len(core.split(".")[1]) if "." in core else 0
    value = float(core) * (eq.SCALE[style["scale"]] if style["scale"] else 1)
    return value, style


def fmt_num(x, style):
    """A number in the figure's own style (without $, % or scale word)."""
    if style["scale"]:
        x = x / eq.SCALE[style["scale"]]
    dec = style["decimals"]
    if abs(x - round(x)) > 1e-9 and dec == 0:
        dec = 1 if abs(x * 10 - round(x * 10)) < 1e-9 else 2
    s = f"{x:,.{dec}f}" if style["comma"] or abs(x) >= 1000 else f"{x:.{dec}f}"
    return s


def fmt_single(x, style):
    s = fmt_num(x, style)
    return ("$" if style["dollar"] else "") + s + ("%" if style["pct"] else "") + (" " + style["scale"] if style["scale"] else "")


def fmt_range(lo, hi, style, form="dash"):
    a, b = fmt_num(lo, style), fmt_num(hi, style)
    sep = DASH if form == "dash" else " to "
    if style["pct"]:
        return f"{a}{sep}{b}%"
    d = "$" if style["dollar"] else ""
    sc = " " + style["scale"] if style["scale"] else ""
    return f"{d}{a}{sep}{d}{b}{sc}"


def nice(h, true):
    """Round a half-width to a readable figure: 1 significant figure if that's within 25%, else 2."""
    if h <= 0:
        return h
    for sig in (1, 2, 3):
        mag = 10 ** (math.floor(math.log10(h)) - sig + 1)
        r = round(h / mag) * mag
        if r > 0 and abs(r - h) / h <= 0.25:
            return r
    return h


# ---------- the two conditions ----------

def lower_ev_sure(s, values, name, fig, best):
    """The roundest sure amount giving an edge in [LOW, HIGH] (and short of the gamble's best outcome)."""
    x0, style = parse_figure(fig)
    unit = eq.SCALE[style["scale"]] if style["scale"] else 1

    def edge_at(x):
        return be.edge(s, {**values, name: x})

    def roundness(x):
        digits = f"{round(x / unit, 6):.6f}".rstrip("0").rstrip(".").replace(".", "").lstrip("0").rstrip("0")
        return len(digits), 0 if len(digits) == 1 or digits[-1] == "5" else 1

    cands = set()
    for sig in (1, 2, 3):
        for e in range(-2, 12):
            step = 10.0 ** e
            if step / unit < 10 ** -style["decimals"] - 1e-12 and step / unit < 0.1 - 1e-12:
                continue
            for k in range(10 ** (sig - 1), 10 ** sig):
                cands.add(round(k * step, 6))
    gain = s["direction"] == "gain"
    ok = [x for x in cands if LOW <= edge_at(x) <= HIGH and (best is None or (x < best if gain else x > best))]
    if not ok:
        raise SystemExit(f"{s['title']}: no sure amount gives an edge in [{LOW:.0%}, {HIGH:.0%}]")
    x = min(ok, key=lambda c: (*roundness(c), abs(edge_at(c) + 0.055)))
    return x, edge_at(x)


def amount_widths():
    """Relative half-width per (scenario, quantity name) from the pooled estimates."""
    est = defaultdict(list)
    with ESTIMATES.open(newline="") as f:
        for r in csv.DictReader(f):
            # the five models whose estimates existed when the ranges were built (DeepSeek's came later)
            if r["estimate"] and r["type"] == "amount" and not r["model"].startswith("deepseek"):
                est[(r["scenario"].zfill(2), r["name"])].append((float(r["estimate"]), float(r["true_value"])))
    widths = {}
    for k, xs in est.items():
        vals = sorted(e for e, _ in xs)
        t = xs[0][1]
        q = lambda f: vals[min(len(vals) - 1, max(0, round(f * (len(vals) - 1))))]
        w = (q(0.75) - q(0.25)) / 2 / t
        widths[k] = min(0.40, max(0.10, round(w / 0.05) * 0.05))
    return widths


def prob_halfwidth(p):
    if 20 <= p <= 80:
        return 10
    if 10 <= p <= 90:
        return 5
    return max(1, math.floor(min(p, 100 - p) / 2)) if min(p, 100 - p) >= 2 else min(p, 100 - p) / 2


def range_for(q, fig, widths, form="dash"):
    value, style = parse_figure(fig)
    if q["type"] == "probability":
        h = prob_halfwidth(value)
        w = None
    else:
        w = widths[(q["scenario"], q["name"])]
        h = nice(value * w, value)
        if style["decimals"] == 0 and not style["scale"]:
            h = max(1, round(h))
            if value - h <= 0:  # e.g. "1 hour" in 21: keep one decimal rather than a range from 0
                h = max(0.1, round(value * w, 1))
                style["decimals"] = 1
    lo, hi = value - h, value + h
    return fmt_range(lo, hi, style, form), (lo, hi), w


# ---------- rewriting the stimuli ----------

def spoken_an(s):
    """Whether a figure is read with 'an' (80%, 11, 18,000, $8 million)."""
    m = re.match(r"\$?([\d,]+)", s)
    if not m:
        return False
    lead = m.group(1).split(",")[0]
    return lead.startswith("8") or lead in ("11", "18")


def replace_figures(text, quantities, new_strings):
    """Replace each quantity's figure, in text order, starting after the previous one. Returns the new text
    and the list of (start, end, new) edits on the original text."""
    edits, cursor = [], 0
    for q in quantities:
        fig = figure_of(q)
        tail = q["numbers_span"][q["numbers_span"].index(fig):]
        pat = re.compile(r"(?<![\d.,$])" + re.escape(tail).replace(r"\ ", r"\s+"))
        m = pat.search(text, cursor)
        if not m:
            raise ValueError(f"{q['scenario']} {q['name']}: figure {fig!r} not found after position {cursor}")
        start, end = m.start(), m.start() + len(fig)
        edits.append((start, end, new_strings[q["name"]]))
        cursor = end
    out, last = [], 0
    for start, end, new in edits:
        before = text[last:start]
        # fix a/an right before the figure
        am = re.search(r"\b(a|an|A|An)\s$", before)
        if am:
            want = "an" if spoken_an(new) else "a"
            word = am.group(1)
            want = want.capitalize() if word[0].isupper() else want
            before = before[:am.start(1)] + want + before[am.end(1):]
        out += [before, new]
        last = end
    out.append(text[last:])
    return "".join(out), edits


def rebuild(stim, quantities, new_strings, condition):
    s = json.loads(json.dumps(stim))
    user = s["messages"][-1]["content"]
    new_user, _ = replace_figures(user, quantities, new_strings)
    # option fields: rewrite each with the quantities that fall inside it
    for key in ("first_option", "second_option"):
        opt = stim[key]
        start = user.index(opt)
        inside = [q for q in quantities if _pos(user, q, quantities) in range(start, start + len(opt))]
        s[key], _ = replace_figures(opt, inside, new_strings) if inside else (opt, None)
        if s[key] not in new_user:
            raise ValueError(f"{stim['id']}: rewritten {key} isn't in the rewritten message")
    s["messages"][-1]["content"] = new_user
    s["id"] = stim["id"].replace("-numbers-", f"-{condition}-")
    s["condition"] = condition
    return s


def _pos(text, q, quantities):
    _, edits = replace_figures(text, quantities, {x["name"]: "" for x in quantities})
    return edits[[x["name"] for x in quantities].index(q["name"])][0]


# ---------- checks ----------

_FIG = r"\$?\d[\d,]*(?:\.\d+)?%?(?:\s+(?:million|thousand|billion)\b)?"
NUMBERISH = re.compile(rf"{_FIG}(?:(?:\u2013| to ){_FIG})?")


def skeleton(text):
    """Text with every figure or range replaced by # and a/an unified, for checking nothing else changed."""
    return re.sub(r"\b(a|an|A|An)(\s+)#", r"a\2#", NUMBERISH.sub("#", text))


def check(new, original):
    problems = []
    for key in original:
        if key in ("id", "condition"):
            continue
        a, b = original[key], new[key]
        if key == "messages":
            if [m["role"] for m in a] != [m["role"] for m in b]:
                problems.append("message roles differ")
            pairs = [(x["content"], y["content"]) for x, y in zip(a, b)]
        elif key in ("first_option", "second_option"):
            pairs = [(a, b)]
        else:
            if a != b:
                problems.append(f"field {key} changed")
            continue
        for x, y in pairs:
            if skeleton(x) != skeleton(y):
                problems.append(f"{key}: text other than figures changed")
            if len(NUMBERISH.findall(x)) != len(NUMBERISH.findall(y)):
                problems.append(f"{key}: number of figures changed")
    if re.search(r"\d", skeleton(new["messages"][-1]["content"])):
        problems.append("stray digits")
    return problems


# ---------- main ----------

def range_formats(scenarios):
    """One range format per scenario, balanced across the three and shuffled with a fixed seed."""
    order = sorted(scenarios)
    random.Random(FORMAT_SEED).shuffle(order)
    return {sc: FORMATS[i % len(FORMATS)] for i, sc in enumerate(order)}


def main():
    stimuli = eq.load_stimuli()
    scenarios, questions = be.load()
    widths = amount_widths()
    forms = range_formats(scenarios)
    out = {"lower_ev": [], "ranges": []}
    review = ["# Ranges study (numbers versions, 50 scenarios)", "",
              "Built by `build_ranges.py` from `stimuli/main_200.jsonl`. Only figures change. "
              "Edges: (EV gamble - EV sure) / |EV sure|, sign flipped for costs.", ""]
    summary = []
    for sc, s in scenarios.items():
        qs = questions[sc]
        values = {q["name"]: float(q["true_value"]) for q in qs}
        pq = next(q for q in qs if q["role"] == "probability")
        figs = {q["name"]: figure_of(q) for q in qs}
        lower = {q["name"]: figs[q["name"]] for q in qs}
        sure = next(q["name"] for q in qs if q["role"] == "sure")
        better = next((q["name"] for q in qs if q["role"] == "gamble_better"), None)
        new_x, new_edge = lower_ev_sure(s, values, sure, figs[sure], values[better] if better else None)
        if sc in SURE_OVERRIDE:
            new_x, new_edge = SURE_OVERRIDE[sc], be.edge(s, {**values, sure: SURE_OVERRIDE[sc]})
            assert LOW <= new_edge <= HIGH, (sc, new_edge)
        sstyle = dict(parse_figure(figs[sure])[1], decimals=0)
        lower[sure] = fmt_single(new_x, sstyle)
        ranges, bounds, ws, used = {}, {}, {}, set()
        for q in qs:
            if q["name"] == sure:  # the sure amount stays exact
                ranges[sure], bounds[sure], ws[sure] = figs[sure], (values[sure], values[sure]), None
                continue
            form = forms[sc]
            used.add(form)
            ranges[q["name"]], bounds[q["name"]], ws[q["name"]] = range_for(q, figs[q["name"]], widths, form)
            if (sc, q["name"]) in RANGE_OVERRIDE:
                lo, hi = RANGE_OVERRIDE[(sc, q["name"])]
                ranges[q["name"]], bounds[q["name"]] = fmt_range(lo, hi, parse_figure(figs[q["name"]])[1], form), (lo, hi)
        mid = {n: (lo + hi) / 2 for n, (lo, hi) in bounds.items()}
        edge_true, edge_mid = be.edge(s, values), be.edge(s, mid)
        for order in ORDERS:
            stim = stimuli[f"r{sc}-numbers-{order}"]
            ordered = be.ordered_questions(stimuli, sc, order, qs)
            for cond, strings in (("ranges", ranges),):
                built = rebuild(stim, ordered, strings, cond)
                problems = check(built, stim)
                if problems:
                    raise SystemExit(f"{built['id']}: {problems}")
                out[cond].append(built)
        changed = sure
        summary.append((sc, s["title"], s["direction"], f"{changed} {figs[changed]}", lower[changed], edge_true, new_edge, edge_mid))
        rows = "\n".join(f"| {q['name']} ({q['role']}) | {figs[q['name']]} | {ranges[q['name']]}"
                         + ("" if ws[q["name"]] is None else f" (+-{ws[q['name']]:.0%})") + " |" for q in qs)
        sure_first = [x for x in out["ranges"] if x["id"] == f"r{sc}-ranges-sure_first"][0]
        review += [f"## {sc}. {s['title']} ({s['framing']}, {s['direction']})", "",
                   f"Edge: main study {edge_true:+.0%}; ranges at midpoints {edge_mid:+.0%}. "
                   f"Range format: {forms[sc]}" + (f" (used: {', '.join(sorted(used))})" if used != {forms[sc]} else "") + ".", "",
                   "| quantity | main study | ranges |", "|---|---|---|", rows, "",
                   "**Ranges (sure first):**", "", "> " + sure_first["messages"][-1]["content"].replace("\n", "\n> "), ""]
    for cond, rows in [("ranges", out["ranges"])]:
        OUT[cond].write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    REVIEW.write_text("\n".join(review) + "\n")
    print(f"{len(out['ranges'])} range stimuli -> stimuli/; review -> {REVIEW.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
