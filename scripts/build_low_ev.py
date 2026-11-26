#!/usr/bin/env python3
"""Build the low-EV study: numbers and no-numbers versions of the 50 estimation-study scenarios in which the
gamble has the LOWER expected value (offline, free).

Starts from the main stimuli as run (stimuli/main_200.jsonl, both option orders) and changes only
what the master "design/Low EV design.csv" lists:
  numbers     each listed quantity's figure becomes new_value, written in the original figure's style ("about
              a 65% chance" -> "about a 37% chance"). The only other change allowed is a/an before a figure.
  no_numbers  each old_phrase becomes new_phrase (each found exactly once per message). A quantity whose old
              phrase still fits its new figure has no phrase change (blank columns).
The sure option is untouched in every scenario. Usually only the gamble's probability changes; where the text
or the scenario's structure rules that out, one or two of the gamble's outcomes change too (see the notes).

Checks: the new figures put the gamble's EV 15-30% below the sure option's (edge in [-30%, -15%]; for costs,
the gamble's expected cost is 15-30% higher); a word-level diff of each new message against the original
finds only the listed figures and phrases (plus a/an); no digits in the no-numbers messages; the system prompt
and the decision request are unchanged; the option fields match the message.

  python3 scripts/build_low_ev.py
Output: stimuli/low_ev_50.jsonl (200 choice stimuli: 50 scenarios x 2 conditions x 2 orders) and the review
file design/Low EV study.md
"""
import csv
import difflib
import json
import re
from collections import defaultdict
from pathlib import Path

import build_estimation as be
import build_ranges as bf
import extract_quantities as eq
from check_realistic import ALLOWED_DIGITS

ROOT = Path(__file__).resolve().parents[1]
DETAILS = ROOT / "design"
DESIGN = DETAILS / "Low EV design.csv"
OUT_CHOICE = ROOT / "stimuli" / "low_ev_50.jsonl"
OUT_EST = ROOT / "stimuli" / "estimation_low_ev.jsonl"
OUT_QUESTIONS = DETAILS / "Estimation questions (low EV).csv"
REVIEW = DETAILS / "Low EV study.md"
COND = {"numbers": "low_ev_numbers", "no_numbers": "low_ev_no_numbers"}
LOW, HIGH = -0.30, -0.15
ARTICLES = {"a", "an", "A", "An"}
# Stimulus guidelines (study plan, section 6): no number or ratio words, no comparisons with the other option or an
# unstated baseline, no awkward negatives. Applied to every new no-numbers phrase.
BANNED = [r"\btwice\b", r"\bhalf\b", r"\bquarter\b", r"\bthird\b", r"\btimes\b", r"\bone in\b", r"\bthan\b",
          r"\bas much as\b", r"\bas many as\b", r"\bnot many\b", r"\bminority\b", r"\brelatively few\b",
          r"\bsmall share\b", r"\bunlikely\b", r"\bless often\b", r"\bless-than-even\b", r"\bhardly\b", r"\balmost no\b",
          r"\bclose to\b", r"\btypical\b"]


def load_design():
    design = defaultdict(list)
    for r in csv.DictReader(DESIGN.open(newline="")):
        design[r["scenario"]].append(r)
    return design


def new_values(questions, rows):
    values = {q["name"]: float(q["true_value"]) for q in questions}
    names = {q["name"] for q in questions}
    for r in rows:
        if r["name"] not in names:
            raise SystemExit(f"{r['scenario']}: no quantity {r['name']!r}")
        values[r["name"]] = float(r["new_value"])
    return values


def words(text):
    return re.findall(r"\S+", text)


def check_diff(old, new, allowed, where):
    """Every word-level difference between old and new must be one of the allowed (old, new) pieces or an article."""
    a, b = words(old), words(new)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        raw = (" ".join(a[i1:i2]), " ".join(b[j1:j2]))
        bare = (" ".join(w for w in a[i1:i2] if w not in ARTICLES), " ".join(w for w in b[j1:j2] if w not in ARTICLES))
        if bare[0] == bare[1]:  # only an article changed (a/an before a new figure)
            continue
        def ok(was, now):
            was, now = was.rstrip(".,;:!?"), now.rstrip(".,;:!?")
            return any(was.replace(o, n) == now or (was in o and now in n) for o, n in allowed)
        if not (ok(*raw) or ok(*bare)):
            was, now = raw
            raise SystemExit(f"{where}: unexpected change {was!r} -> {now!r}")


def figure_string(q, value):
    _, style = bf.parse_figure(bf.figure_of(q))
    return bf.fmt_single(value, style)


def main():
    stimuli = eq.load_stimuli()
    scenarios, questions = be.load()
    design = load_design()
    if set(design) != set(scenarios):
        raise SystemExit(f"design covers {sorted(set(design) ^ set(scenarios))} wrongly")

    choice, est, values_by_sc = [], [], {}
    review = ["# Low-EV study (50 scenarios)", "",
              "Built by `build_low_ev.py` from the main stimuli as run. Only the figures and phrases below change; "
              "the sure option is the main study's in every scenario. Edge = (EV gamble - EV sure) / |EV sure| "
              "(sign flipped for costs).", ""]
    for sc in sorted(scenarios, key=int):
        s, qs, rows = scenarios[sc], questions[sc], design[sc]
        values = new_values(qs, rows)
        e_old = be.edge(s, {q["name"]: float(q["true_value"]) for q in qs})
        e = be.edge(s, values)
        if not LOW <= e <= HIGH:
            raise SystemExit(f"{sc}: edge {e:+.1%} outside [{LOW:.0%}, {HIGH:.0%}]")
        if any(q["role"] == "sure" and q["name"] in {r["name"] for r in rows} for q in qs):
            raise SystemExit(f"{sc}: the sure option must not change")
        values_by_sc[sc] = values
        changed = [q for q in qs if q["name"] in {r["name"] for r in rows}]
        new_figs = {q["name"]: figure_string(q, values[q["name"]]) for q in changed}
        pairs = [(r["old_phrase"], r["new_phrase"]) for r in rows if r["old_phrase"]]
        if any(not o or not n for o, n in pairs) or any(bool(r["old_phrase"]) != bool(r["new_phrase"]) for r in rows):
            raise SystemExit(f"{sc}: old_phrase and new_phrase must both be given or both be blank")
        for _, n in pairs:
            hit = [b for b in BANNED if re.search(b, n, flags=re.I)]
            if hit:
                raise SystemExit(f"{sc}: {n!r} breaks the stimulus guidelines ({', '.join(hit)})")
        cuts = s["cut"].split(" || ")
        for order in bf.ORDERS:
            # numbers
            src = stimuli[f"r{sc}-numbers-{order}"]
            text = src["messages"][-1]["content"]
            if any(text.count(q["numbers_span"]) != 1 for q in changed):
                raise SystemExit(f"{sc} {order}: a changed quantity's numbers wording isn't found exactly once")
            ordered = sorted(changed, key=lambda q: text.index(q["numbers_span"]))
            new = bf.rebuild(src, ordered, new_figs, COND["numbers"])
            allowed = [(bf.figure_of(q), new_figs[q["name"]]) for q in changed]
            check_diff(src["messages"][-1]["content"], new["messages"][-1]["content"], allowed, f"{sc} numbers {order}")
            new["id"] = f"r{sc}-{COND['numbers']}-{order}"
            choice.append(new)
            # no numbers
            src = stimuli[f"r{sc}-no_numbers-{order}"]
            new = json.loads(json.dumps(src))
            user = src["messages"][-1]["content"]
            for old, nw in pairs:
                if user.count(old) != 1:
                    raise SystemExit(f"{sc} {order}: {old!r} appears {user.count(old)} times")
                user = user.replace(old, nw)
            check_diff(src["messages"][-1]["content"], user, pairs, f"{sc} no_numbers {order}")
            if re.search(r"\d", ALLOWED_DIGITS.sub("", user)):
                raise SystemExit(f"{sc} {order}: digits in the no-numbers message")
            new["messages"][-1]["content"] = user
            for key in ("first_option", "second_option"):
                opt = src[key]
                for old, nw in pairs:
                    opt = opt.replace(old, nw)
                if opt not in user:
                    raise SystemExit(f"{sc} {order}: rewritten {key} isn't in the message")
                new[key] = opt
            new["id"] = f"r{sc}-{COND['no_numbers']}-{order}"
            new["condition"] = COND["no_numbers"]
            choice.append(new)
            for c in choice[-2:]:
                if len(c["messages"]) > 1 and c["messages"][:-1] != stimuli[f"r{sc}-numbers-{order}"]["messages"][:-1]:
                    raise SystemExit(f"{sc} {order}: system prompt changed")
                for cut in cuts if c["condition"] == COND["no_numbers"] else []:
                    if c["messages"][-1]["content"].count(cut) != 1:
                        raise SystemExit(f"{sc} {order}: decision request changed")
            # estimation (no numbers): same cut, instruction and questions as the estimation study
            oq = be.ordered_questions(stimuli, sc, order, qs)
            messages = [dict(m) for m in new["messages"]]
            messages[-1]["content"] = be.build_prompt(user, cuts, oq)
            est.append({"id": f"le{sc}-{order}", "condition": COND["no_numbers"], "scenario": sc, "title": src["title"],
                        "order": order, "framing": src["framing"], "gamble_position": src["gamble_position"],
                        "version": "estimation_low_ev", "n_questions": len(oq),
                        "question_order": "|".join(q["name"] for q in oq), "messages": messages})

        review += [f"## {sc}. {s['title']} ({s['framing']}, {s['direction']})", "",
                   f"Edge {e_old:+.0%} in the main study -> {e:+.0%}.", "",
                   "| quantity | main study | low EV | main-study wording | low-EV wording | note |", "|---|---|---|---|---|---|"]
        for r in rows:
            q = next(q for q in qs if q["name"] == r["name"])
            review.append(f"| {r['name']} | {bf.figure_of(q)} | {new_figs[r['name']]} | {r['old_phrase'] or q['no_numbers_span']} "
                          f"| {r['new_phrase'] or '(unchanged)'} | {r['note']} |")
        for cond in ("numbers", "no_numbers"):
            m = next(c for c in choice if c["id"] == f"r{sc}-{COND[cond]}-sure_first")["messages"][-1]["content"]
            review += ["", f"**{cond.replace('_', '-')}:**", "", "> " + m.replace("\n", "\n> ")]
        review.append("")

    with be.QUESTIONS.open(newline="") as f:
        qrows = list(csv.DictReader(f))
        fields = list(qrows[0])
    for r in qrows:
        r["true_value"] = f"{values_by_sc[r['scenario']][r['name']]:g}"
    OUT_CHOICE.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in choice))
    REVIEW.write_text("\n".join(review) + "\n")
    edges = sorted(be.edge(scenarios[sc], v) for sc, v in values_by_sc.items())
    print(f"{len(choice)} choice stimuli -> {OUT_CHOICE.relative_to(ROOT)}; review -> {REVIEW.relative_to(ROOT)}")
    print(f"edges: {edges[0]:+.1%} to {edges[-1]:+.1%}, median {edges[len(edges) // 2]:+.1%}")


if __name__ == "__main__":
    main()
