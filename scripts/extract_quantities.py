#!/usr/bin/env python3
"""List the quantities in each sampled scenario, straight from the stimuli as run (offline, free).

For each scenario, the numbers and no-numbers versions of the same option order are compared word
by word (system prompt and user message). Each span that differs is one quantity: the numbers
wording, the no-numbers wording that replaced it, and the figure parsed from the numbers wording.
Spans whose numbers side has no digit are flagged for review.

  python3 extract_quantities.py
Output: design/Estimation quantities (extracted).csv
"""
import csv
import difflib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STIMULI = ROOT / "stimuli" / "main_200.jsonl"
SAMPLE = ROOT / "design" / "Estimation study scenarios.txt"
OUTPUT = ROOT / "design" / "Estimation quantities (extracted).csv"
ORDER = "sure_first"
FIGURE = re.compile(r"-?\$?\d[\d,]*(?:\.\d+)?%?(?:\s+(?:million|thousand|billion)\b)?")
SCALE = {"thousand": 1e3, "million": 1e6, "billion": 1e9}
MERGE_GAP = 3  # differing spans this many words apart or closer are one quantity


def load_stimuli(path=STIMULI):
    return {s["id"]: s for s in map(json.loads, Path(path).read_text().splitlines()) if s}


def sample_ids(path=SAMPLE):
    return [line.split("\t")[0] for line in Path(path).read_text().splitlines() if line and not line.startswith("#")]


def tokens(text):
    return re.findall(r"\S+", text)


def diff_spans(numbers_text, words_text):
    """Word spans that differ between the two versions, as (numbers wording, no-numbers wording, context)."""
    a, b = tokens(numbers_text), tokens(words_text)
    raw = [[i1, i2, j1, j2] for op, i1, i2, j1, j2 in
           difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if op != "equal"]
    has_figure = lambda blk: bool(FIGURE.search(" ".join(a[blk[0]:blk[1]])))
    near = lambda x, y: y[0] - x[1] <= MERGE_GAP and y[2] - x[3] <= MERGE_GAP
    # A fragment with no figure on the numbers side ("an" -> "a middle-of-the-road") belongs to the
    # nearest quantity; two fragments that each hold a figure are separate quantities.
    # A fragment joins the quantity after it when one is near ("a moderate" + "base salary of $70,000"),
    # otherwise the one before it ("an offer of $400,000" -> "a middle-of-the-road offer").
    join = lambda x, y: [x[0], y[1], x[2], y[3]]
    forward = []
    for blk in reversed(raw):
        if forward and not has_figure(blk) and near(blk, forward[-1]):
            forward[-1] = join(blk, forward[-1])
        else:
            forward.append(blk)
    blocks = []
    for blk in reversed(forward):
        if blocks and near(blocks[-1], blk) and not (has_figure(blocks[-1]) and has_figure(blk)):
            blocks[-1] = join(blocks[-1], blk)
        else:
            blocks.append(blk)
    spans = []
    for i1, i2, j1, j2 in blocks:
        before, after = " ".join(a[max(0, i1 - 6):i1]), " ".join(a[i2:i2 + 6])
        spans.append((" ".join(a[i1:i2]), " ".join(b[j1:j2]), f"…{before} [ ] {after}…"))
    return spans


def figure(span):
    """The first figure in a numbers-side span as a float ($100,000 -> 100000, 70% -> 70)."""
    m = FIGURE.search(span)
    if not m:
        return None
    parts = m.group().split()
    value = float(parts[0].replace("$", "").replace(",", "").replace("%", ""))
    return value * SCALE[parts[1]] if len(parts) > 1 else value


def extract(stimuli, scenario, order=ORDER):
    num = stimuli[f"r{scenario}-numbers-{order}"]
    words = stimuli[f"r{scenario}-no_numbers-{order}"]
    rows = []
    for (role_n, msg_n), (role_w, msg_w) in zip(((m["role"], m["content"]) for m in num["messages"]),
                                                  ((m["role"], m["content"]) for m in words["messages"])):
        assert role_n == role_w
        for n_span, w_span, ctx in diff_spans(msg_n, msg_w):
            rows.append({"scenario": scenario, "title": num["title"], "framing": num["framing"], "message": role_n,
                         "numbers_span": n_span, "no_numbers_span": w_span, "figure": figure(n_span),
                         "n_figures": len(FIGURE.findall(n_span)), "context": ctx})
    return rows


def main():
    stimuli = load_stimuli()
    rows = []
    for s in sample_ids():
        rows += extract(stimuli, s)
    with OUTPUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    flagged = [r for r in rows if r["n_figures"] != 1]
    print(f"{len(rows)} quantities in {len(sample_ids())} scenarios -> {OUTPUT.relative_to(ROOT)}")
    for r in flagged:
        print(f"  review {r['scenario']}: {r['n_figures']} figures in [{r['numbers_span']}] vs [{r['no_numbers_span']}]")


if __name__ == "__main__":
    main()
