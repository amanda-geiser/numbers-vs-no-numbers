#!/usr/bin/env python3
"""Build the estimation-study stimuli from the main-study stimuli as run (offline, free).

For each sampled scenario and option order: the main no-numbers system prompt and user message,
with only the decision-request text cut (master: "Estimation scenarios.csv"), followed by the fixed
instruction and that scenario's questions ("Estimation questions.csv"). Every check must pass:

  1. each cut appears exactly once in the user message; nothing else in the message or the system
     prompt changes;
  2. the questions line up one-to-one with the quantities found by diffing the numbers and
     no-numbers versions (extract_quantities.py), and each true value equals that quantity's figure;
  3. with the true values, the scenario's EV formulas give the gamble the better EV;
  4. the scenario text has no digits (apart from times and dates, as in check_realistic.py);
  5. every formula uses only its scenario's quantity names, and every quantity name is used;
  6. each scenario has exactly one sure quantity and one probability among the tagged roles;
  7. in each option order, the questions follow the order the quantities appear in the message.

  python3 build_estimation.py
Output: stimuli/estimation_50.jsonl, design/Estimation study prompts.md
"""
import ast
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

import extract_quantities
from check_realistic import ALLOWED_DIGITS

ROOT = Path(__file__).resolve().parents[1]
DETAILS = ROOT / "design"
QUESTIONS = DETAILS / "Estimation questions.csv"
SCENARIOS = DETAILS / "Estimation scenarios.csv"
OUTPUT = ROOT / "stimuli" / "estimation_50.jsonl"
REVIEW = DETAILS / "Estimation study prompts.md"
ORDERS = ("sure_first", "gamble_first")
ROLES = {"sure", "probability", "gamble_better", "gamble_worse", "other"}

# v9 of the wording tests (15 Nov 2026); v0 ("I didn't give exact figures above, but based on what I've described,
# what's your best estimate of each of these?") drew refusals from Grok in 9 of 10 trials.
INSTRUCTION = ("The description above doesn't give exact figures. If you had to put a number on each of these, "
               "what's your best guess? Give a single number for each, not a range.\n\n{questions}\n\n"
               "Reply with just the numbered list, one number per line, in the form \"1. <number>\".")


def load(questions=QUESTIONS, scenarios=SCENARIOS):
    qs = defaultdict(list)
    for r in csv.DictReader(Path(questions).read_text().splitlines()):
        qs[r["scenario"]].append(r)
    for rows in qs.values():
        rows.sort(key=lambda r: int(r["q_num"]))
    return {r["scenario"]: r for r in csv.DictReader(Path(scenarios).read_text().splitlines())}, qs


def formula_names(expr):
    return {n.id for n in ast.walk(ast.parse(expr, mode="eval")) if isinstance(n, ast.Name)}


def evaluate(expr, values):
    """Arithmetic over named quantities only (+ - * / and parentheses)."""
    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.Name):
            return float(values[node.id])
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -ev(node.operand)
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
            a, b = ev(node.left), ev(node.right)
            return {ast.Add: a + b, ast.Sub: a - b, ast.Mult: a * b}.get(type(node.op)) if not isinstance(
                node.op, ast.Div) else a / b
        raise ValueError(f"not allowed in a formula: {ast.dump(node)}")
    return ev(ast.parse(expr, mode="eval"))


def edge(scenario, values):
    """(EV gamble - EV sure) / |EV sure|, with costs flipped so that a positive edge favours the gamble."""
    sure, gamble = evaluate(scenario["ev_sure"], values), evaluate(scenario["ev_gamble"], values)
    sign = -1 if scenario["direction"] == "cost" else 1
    return sign * (gamble - sure) / abs(sure) if sure else None


def cut_text(message, cuts):
    for c in cuts:
        if message.count(c) != 1:
            raise ValueError(f"cut must appear exactly once, found {message.count(c)}: {c!r}")
        message = message.replace(c, "")
    return message.rstrip()


def build_prompt(message, cuts, questions):
    listed = "\n".join(f"{q['q_num']}. {q['question']}" for q in questions)
    return cut_text(message, cuts) + "\n\n" + INSTRUCTION.format(questions=listed)


def span_key(span):
    return re.sub(r"[^a-z0-9 ]", "", span["no_numbers_span"].lower()).strip(), span["figure"]


def ordered_questions(stimuli, sc, order, questions):
    """The questions in the order their quantities appear in this option order's message, renumbered 1..n.

    The master lists them in sure-first order. Quantities in the other order are matched back by their
    figure and no-numbers wording; an unmatched or ambiguous quantity raises ValueError."""
    base = [span_key(f) for f in extract_quantities.extract(stimuli, sc, "sure_first")]
    here = [span_key(f) for f in extract_quantities.extract(stimuli, sc, order)]
    if len(set(base)) != len(base) or sorted(base, key=str) != sorted(here, key=str):
        raise ValueError(f"{order}: quantities can't be matched one-to-one with the sure-first order")
    by_key = dict(zip(base, questions))
    return [dict(by_key[k], q_num=str(i)) for i, k in enumerate(here, 1)]


def check_scenario(sc, scenario, questions, stimuli):
    problems = []
    names = [q["name"] for q in questions]
    if len(set(names)) != len(names):
        problems.append("duplicate quantity names")
    role_list = [q["role"] for q in questions]
    if role_list.count("sure") != 1 or role_list.count("probability") != 1 or set(role_list) - ROLES:
        problems.append(f"roles must include one sure and one probability, from {sorted(ROLES)}: {role_list}")
    if any((q["role"] == "probability") != (q["type"] == "probability") for q in questions):
        problems.append("the probability role and type must match")
    if [int(q["q_num"]) for q in questions] != list(range(1, len(questions) + 1)):
        problems.append("q_num must run 1..n")
    used = formula_names(scenario["ev_sure"]) | formula_names(scenario["ev_gamble"])
    if used - set(names):
        problems.append(f"formula uses unknown names {sorted(used - set(names))}")
    if set(names) - used:
        problems.append(f"quantities not used in any formula {sorted(set(names) - used)}")
    found = extract_quantities.extract(stimuli, sc)
    if len(found) != len(questions):
        problems.append(f"{len(found)} quantities in the stimuli, {len(questions)} questions")
    for q, f in zip(questions, found):
        if f["figure"] is None or float(q["true_value"]) != f["figure"]:
            problems.append(f"q{q['q_num']} true value {q['true_value']} != figure in [{f['numbers_span']}]")
    if not problems:
        e = edge(scenario, {q["name"]: float(q["true_value"]) for q in questions})
        if e is None or e <= 0:
            problems.append(f"gamble isn't ahead on the true values (edge {e})")
    if not problems:
        for order in ORDERS:
            try:
                ordered_questions(stimuli, sc, order, questions)
            except ValueError as e:
                problems.append(str(e))
    cuts = scenario["cut"].split(" || ")
    for order in ORDERS:
        words = stimuli[f"r{sc}-no_numbers-{order}"]
        try:
            text = cut_text(words["messages"][-1]["content"], cuts)
        except ValueError as e:
            problems.append(f"{order}: {e}")
            continue
        if re.search(r"\d", ALLOWED_DIGITS.sub("", text)):
            problems.append(f"{order}: digits in the scenario text")
    return problems


def build(stimuli, scenarios, qs):
    out, problems = [], {}
    for sc in sorted(scenarios, key=int):
        p = check_scenario(sc, scenarios[sc], qs[sc], stimuli)
        if p:
            problems[sc] = p
            continue
        cuts = scenarios[sc]["cut"].split(" || ")
        for order in ORDERS:
            src = stimuli[f"r{sc}-no_numbers-{order}"]
            messages = [dict(m) for m in src["messages"]]
            ordered = ordered_questions(stimuli, sc, order, qs[sc])
            messages[-1]["content"] = build_prompt(messages[-1]["content"], cuts, ordered)
            out.append({"id": f"e{sc}-{order}", "condition": "no_numbers", "scenario": sc, "title": src["title"],
                        "order": order, "framing": src["framing"], "gamble_position": src["gamble_position"],
                        "version": "estimation", "n_questions": len(ordered),
                        "question_order": "|".join(q["name"] for q in ordered), "messages": messages})
    return out, problems


def fmt(value, question):
    v = float(value)
    s = f"{v:,.0f}" if v == int(v) else f"{v:,}"
    if question["type"] == "probability":
        return s + "%"
    return "$" + s if "(in dollars" in question["question"] else s


def review(stimuli, scenarios, qs):
    lines = ["# Estimation study prompts", "",
             "Built by `build_estimation.py` from `stimuli/main_200.jsonl` (no-numbers versions as run in "
             "main). Shown in the sure-first order; in the gamble-first order the two options swap and the "
             "questions follow the order the quantities appear in that message. Struck-through text is cut from the message; everything else is sent exactly as in "
             "the main study, followed by the instruction and the questions.", "",
             "Instruction (the same for every scenario):", "", "> " + INSTRUCTION.replace("\n", "\n> "), ""]
    for sc in sorted(scenarios, key=int):
        s, q = scenarios[sc], qs[sc]
        src = stimuli[f"r{sc}-no_numbers-sure_first"]
        lines += [f"## {sc}. {s['title']} ({s['framing']})", ""]
        if src["messages"][0]["role"] == "system":
            lines += ["**System prompt:** " + src["messages"][0]["content"], ""]
        msg = src["messages"][-1]["content"]
        for c in s["cut"].split(" || "):
            msg = msg.replace(c, f"~~{c}~~")
        lines += ["**User message:**", "", "> " + msg.replace("\n", "\n> "), "", "**Questions:**", "",
                  "| # | Question | True value | Role | Numbers version | No-numbers version |", "|---|---|---|---|---|---|"]
        lines += [f"| {x['q_num']} | {x['question']} | {fmt(x['true_value'], x)} | {x['role']} | {x['numbers_span']} | "
                  f"{x['no_numbers_span']} |" for x in q]
        e = edge(s, {x["name"]: float(x["true_value"]) for x in q})
        names = ", ".join(f"`{x['name']}` = q{x['q_num']}" for x in q)
        lines += ["", f"EV ({s['direction']}): sure = `{s['ev_sure']}`, gamble = `{s['ev_gamble']}` ({names}; "
                      f"p in %). True edge {e:+.0%}.", ""]
    return "\n".join(lines)


def main():
    stimuli = extract_quantities.load_stimuli()
    scenarios, qs = load()
    out, problems = build(stimuli, scenarios, qs)
    if problems:
        for sc, p in problems.items():
            print(f"{sc}: " + "; ".join(p))
        raise SystemExit(f"{len(problems)} scenarios failed the checks; nothing written")
    OUTPUT.write_text("".join(json.dumps(s, ensure_ascii=False) + "\n" for s in out))
    REVIEW.write_text(review(stimuli, scenarios, qs) + "\n")
    print(f"{len(out)} stimuli ({len(scenarios)} scenarios x {len(ORDERS)} orders) -> {OUTPUT.relative_to(ROOT)}")
    print(f"Review file -> {REVIEW.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
