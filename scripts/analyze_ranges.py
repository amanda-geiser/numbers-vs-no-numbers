#!/usr/bin/env python3
"""Ranges study: risky-choice rates with numeric ranges, against the main study's numbers and no-numbers
versions of the same 50 scenarios.

Reads runs/ranges-<model>/choices.csv for each model whose folder exists, and runs/main/choices.csv.gz.
No choice counts as not choosing the risky option; empty replies are left out.

  python3 scripts/analyze_ranges.py
Output: analysis/ranges/summary.txt, by_scenario.csv
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "ranges"
# folder suffix -> model id in runs/main
MODELS = {"opus": "anthropic/claude-opus-5.5", "gpt": "openai/gpt-6-astra", "gemini": "google/gemini-4-argon",
          "grok": "x-ai/grok-4.7", "deepseek": "deepseek/deepseek-v4-pro", "qwen": "qwen/qwen3.8-27b"}
CODED = ["gamble", "sure", "no_choice"]


def main():
    main_study = pd.read_csv(ROOT / "runs/main/choices.csv.gz", dtype=str, usecols=["model", "scenario", "condition", "choice"])
    main_study = main_study[main_study.choice.isin(CODED)]
    per = lambda d: d.groupby("scenario").choice.apply(lambda s: (s == "gamble").mean())
    lines = ["Risky-choice rate on the 50 ranges scenarios (mean over scenarios; no choice counts as not choosing it)", "",
             f"{'model':10}{'no numbers':>12}{'numbers':>10}{'ranges':>10}"]
    tables = []
    for key, full_id in MODELS.items():
        path = ROOT / "runs" / f"ranges-{key}" / "choices.csv"
        if not path.exists():
            lines.append(f"{key:10}not run")
            continue
        rng = pd.read_csv(path, dtype=str, usecols=["scenario", "choice"])
        rng = rng[rng.choice.isin(CODED)]
        ms = main_study[(main_study.model == full_id) & main_study.scenario.isin(rng.scenario.unique())]
        t = pd.DataFrame({"no_numbers": per(ms[ms.condition == "no_numbers"]), "numbers": per(ms[ms.condition == "numbers"]),
                          "ranges": per(rng)})
        lines.append(f"{key:10}{t.no_numbers.mean():12.1%}{t.numbers.mean():10.1%}{t.ranges.mean():10.1%}")
        tables.append(t.assign(model=key).reset_index())
    table = pd.concat(tables)
    avg = table.groupby("model")[["no_numbers", "numbers", "ranges"]].mean().mean()
    lines.append(f"{'all':10}{avg.no_numbers:12.1%}{avg.numbers:10.1%}{avg.ranges:10.1%}   (models weighted equally)")
    OUT.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT / "by_scenario.csv", index=False)
    (OUT / "summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
