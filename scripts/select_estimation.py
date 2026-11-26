#!/usr/bin/env python3
"""Draw the 50 scenarios for the estimation study (offline, free, reproducible).

Stratified random draw from the 200 scenarios: 25 agent and 25 advice, and within each
framing, decision levels (individual / organization / public policy) in proportion to the 100
scenarios of that framing (largest-remainder rounding). Strata come from the context codes.

  python3 select_estimation.py            write the list
  python3 select_estimation.py --check    confirm the saved list matches the draw
"""
import argparse
import csv
import random
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODES = ROOT / "design" / "Context codes.csv"
OUTPUT = ROOT / "design" / "Estimation study scenarios.txt"
SEED = 20261115
PER_FRAMING = 25


def allocate(counts, total):
    """Split `total` across strata in proportion to `counts`, by largest remainder (ties by name)."""
    whole = sum(counts.values())
    exact = {k: total * n / whole for k, n in counts.items()}
    share = {k: int(v) for k, v in exact.items()}
    for k in sorted(exact, key=lambda k: (-(exact[k] - share[k]), k))[: total - sum(share.values())]:
        share[k] += 1
    return share


def draw(rows, seed=SEED, per_framing=PER_FRAMING):
    rng = random.Random(seed)
    chosen = []
    for framing in ("agent", "advice"):
        pool = [r for r in rows if r["realistic_framing"] == framing]
        quota = allocate(Counter(r["decision_level"] for r in pool), per_framing)
        for level in sorted(quota):
            ids = sorted(r["scenario"] for r in pool if r["decision_level"] == level)
            chosen += rng.sample(ids, quota[level])
    return sorted(chosen, key=int)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = list(csv.DictReader(CODES.open()))
    chosen = draw(rows)
    by_id = {r["scenario"]: r for r in rows}
    lines = [f"{s}\t{by_id[s]['realistic_framing']}\t{by_id[s]['decision_level']}\t{by_id[s]['title']}" for s in chosen]
    text = (f"# Estimation study sample: seed {SEED}, {PER_FRAMING} agent + {PER_FRAMING} advice, decision levels "
            f"in proportion within framing (select_estimation.py)\n" + "\n".join(lines) + "\n")
    if args.check:
        same = OUTPUT.exists() and OUTPUT.read_text() == text
        raise SystemExit(0 if same else "Saved list differs from the draw")
    OUTPUT.write_text(text)
    print(text)
    print(Counter((by_id[s]["realistic_framing"], by_id[s]["decision_level"]) for s in chosen))


if __name__ == "__main__":
    main()
