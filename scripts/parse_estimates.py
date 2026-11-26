#!/usr/bin/env python3
"""Parse the estimation replies into one row per trial x quantity (offline, free; standard library).

Each reply should be a numbered list ("1. 60000"). The parser takes the first number on each
numbered line and allows $, %, commas, ~, words like "about", and k / thousand / million / billion
(also $1.2M). A range ("300-400", "300 to 400") is recorded as its midpoint and flagged. Empty,
cut-off and refused replies are kept as missing estimates: they are data and are never retried.

  python3 parse_estimates.py [--experiment estimation] [--questions <master csv>]
Output: runs/<experiment>/estimates.csv, runs/<experiment>/trials.csv (one row per trial, with the
implied EV edge when every quantity was estimated)
"""
import argparse
import csv
import re
from pathlib import Path

import build_estimation

ROOT = Path(__file__).resolve().parents[1]
SCALE = {"k": 1e3, "thousand": 1e3, "m": 1e6, "mm": 1e6, "million": 1e6, "b": 1e9, "bn": 1e9, "billion": 1e9}
NUM = r"-?\d[\d,]*(?:\.\d+)?|-?\.\d+"
SCALE_RE = r"(?:\s*(k|thousand|mm|m|million|bn|b|billion)\b)?"
VALUE = re.compile(rf"\$?\s*({NUM}){SCALE_RE}\s*%?", re.I)
RANGE = re.compile(rf"\$?\s*({NUM}){SCALE_RE}\s*%?\s*(?:-|–|—|to)\s*\$?\s*({NUM}){SCALE_RE}", re.I)
LINE = re.compile(r"^\s*(?:#+\s*)?(\d{1,2})\s*[.):]\s*(.*)$")


def number(text, scale):
    value = float(text.replace(",", ""))
    return value * SCALE[scale.lower()] if scale else value


def answer_part(text, question=""):
    """Drop markdown, an echoed question and "0 to 100" scale wording; keep what follows the last : or =."""
    text = re.sub(r"[*_`]", "", text).strip()
    if question and text.lower().startswith(question.lower()):
        text = text[len(question):]
    text = re.sub(r"\((?:as a )?(?:percentage )?(?:from )?0 to 100\)|from 0 to 100|0\s*(?:-|–|to)\s*100 scale", "", text, flags=re.I)
    for sep in (":", "=", "→", "->"):
        if sep in text and re.search(r"\d", text.rsplit(sep, 1)[1]):
            text = text.rsplit(sep, 1)[1]
    return text


def parse_value(text, question=""):
    """(value, flag) for the answer part of one numbered line; (None, 'no_number') if none."""
    text = answer_part(text, question)
    m = VALUE.search(text)
    if not m:
        return None, "no_number"
    r = RANGE.search(text)
    if r and r.start() == m.start():
        lo, hi = number(r.group(1), r.group(2) or r.group(4)), number(r.group(3), r.group(4))
        return (lo + hi) / 2, "range"
    return number(m.group(1), m.group(2)), ""


def parse_reply(reply, questions):
    """{q_num: (value, flag)} for each question; the first line for each number wins."""
    by_num = {int(q["q_num"]): q["question"] for q in questions}
    out = {}
    for line in (reply or "").splitlines():
        m = LINE.match(re.sub(r"[*_`]", "", line))
        if not m:
            continue
        q = int(m.group(1))
        if q in by_num and q not in out:
            out[q] = parse_value(m.group(2), by_num[q])
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--experiment", default="estimation")
    parser.add_argument("--questions", default=str(build_estimation.QUESTIONS),
                        help="questions master with the true values (default: the estimation study's)")
    args = parser.parse_args()
    run_dir = ROOT / "runs" / args.experiment
    scenarios, qs = build_estimation.load(questions=args.questions)
    est_rows, trial_rows = [], []
    for r in csv.DictReader((run_dir / "results.csv").open()):
        sc = r["scenario"]
        by_name = {q["name"]: q for q in qs[sc]}
        # Question numbers follow this stimulus's option order (question_order lists the names as asked).
        questions = [dict(by_name[n], q_num=str(i)) for i, n in enumerate(r["question_order"].split("|"), 1)]
        parsed = parse_reply(r["response"] if r["status"] == "ok" else "", questions)
        values = {}
        for q in questions:
            value, flag = parsed.get(int(q["q_num"]), (None, "missing_line"))
            if not r["response"]:
                flag = "empty_reply" if r["status"] == "ok" else r["status"]
            est_rows.append({"model": r["model"], "stimulus_id": r["stimulus_id"], "scenario": sc, "order": r["order"],
                             "repeat": r["repeat"], "q_num": q["q_num"], "name": q["name"], "type": q["type"],
                             "true_value": q["true_value"], "estimate": "" if value is None else value, "flag": flag})
            if value is not None:
                values[q["name"]] = value
        complete = len(values) == len(questions)
        e = None
        if complete:
            try:
                e = build_estimation.edge(scenarios[sc], values)
            except ZeroDivisionError:
                e = None
        trial_rows.append({"model": r["model"], "stimulus_id": r["stimulus_id"], "scenario": sc, "order": r["order"],
                           "repeat": r["repeat"], "status": r["status"], "finish_reason": r.get("finish_reason", ""),
                           "n_parsed": len(values), "n_questions": len(questions), "complete": int(complete),
                           "edge": "" if e is None else e, "gamble_ahead": "" if e is None else int(e > 0)})
    for name, rows in (("estimates.csv", est_rows), ("trials.csv", trial_rows)):
        with (run_dir / name).open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    n_complete = sum(t["complete"] for t in trial_rows)
    flags = {}
    for e in est_rows:
        if e["flag"]:
            flags[e["flag"]] = flags.get(e["flag"], 0) + 1
    print(f"{len(trial_rows)} trials, {n_complete} with every quantity parsed; flags: {flags or 'none'}")
    print(f"-> {run_dir / 'estimates.csv'}, {run_dir / 'trials.csv'}")


if __name__ == "__main__":
    main()
