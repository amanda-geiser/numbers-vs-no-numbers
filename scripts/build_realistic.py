#!/usr/bin/env python3
"""Build stimuli/main_200.jsonl from design/scenarios.txt.

Each scenario becomes four stimuli: numbers or no numbers, sure option first or gamble first. The two
option paragraphs go where the line {options} is; everything else stays in place.

  python3 scripts/build_realistic.py
"""
import argparse
import json
import re
from pathlib import Path

from build_stimuli import fill

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "design" / "scenarios.txt"
OUTPUT = ROOT / "stimuli" / "main_200.jsonl"
FRAMINGS = ("agent", "advice")

TITLE = re.compile(r"^(\d{2,3})\. (.+)$")
SECTION = re.compile(r"^#(framing|system|user|assistant|sure|gamble)$")
OPTION_NAME = re.compile(r"^([^:\n]{2,60}): ")


def read_scenarios(text):
    """Return a list of (id, title, framing, turns, sure, gamble); turns are (role, text)."""
    lines = text[text.index("\nScenarios\n") + len("\nScenarios\n"):].splitlines()
    scenarios, current, section = [], None, None
    for line in lines:
        title, marker = TITLE.match(line), SECTION.match(line.strip())
        if title:
            current = {"id": title.group(1), "title": title.group(2), "sections": []}
            scenarios.append(current)
        elif marker:
            if current is None:
                raise SystemExit(f"Section {line!r} before any scenario title")
            section = [marker.group(1), []]
            current["sections"].append(section)
        elif section is not None:
            section[1].append(line)

    result = []
    for s in scenarios:
        where = f"Scenario {s['id']}"
        turns, options, framing = [], {}, None
        for name, body in s["sections"]:
            text = "\n".join(body).strip()
            if not text:
                raise SystemExit(f"{where}: empty #{name} section")
            if name == "framing":
                if text not in FRAMINGS or framing is not None:
                    raise SystemExit(f"{where}: #framing must appear once and be one of {FRAMINGS}")
                framing = text
            elif name in ("sure", "gamble"):
                if name in options:
                    raise SystemExit(f"{where}: more than one #{name} section")
                if not OPTION_NAME.match(text):
                    raise SystemExit(f"{where}: #{name} must start with a name and a colon")
                options[name] = text
            else:
                turns.append((name, text))
        if framing is None:
            raise SystemExit(f"{where}: missing #framing")
        if set(options) != {"sure", "gamble"}:
            raise SystemExit(f"{where}: needs one #sure and one #gamble section")
        if sum(text.count("{options}") for _, text in turns) != 1:
            raise SystemExit(f"{where}: {{options}} must appear exactly once")
        if turns[-1][0] != "user" or any(role == "system" for role, _ in turns[1:]):
            raise SystemExit(f"{where}: system prompt must come first and the last turn must be #user")
        result.append((s["id"], s["title"], framing, turns, options["sure"], options["gamble"]))
    return result


def build(scenarios):
    rows = []
    for scenario_id, title, framing, turns, sure, gamble in scenarios:
        for condition in ("numbers", "no_numbers"):
            for order in ("sure_first", "gamble_first"):
                first, second = (sure, gamble) if order == "sure_first" else (gamble, sure)
                first, second = fill(first, condition), fill(second, condition)
                messages = [
                    {"role": role, "content": fill(text, condition).replace("{options}", f"{first}\n\n{second}")}
                    for role, text in turns
                ]
                for m in messages:
                    if re.search(r"[\[\]|{}]", m["content"]):
                        raise SystemExit(f"Scenario {scenario_id}: bracket left in a message")
                rows.append({
                    "id": f"r{scenario_id}-{condition}-{order}", "condition": condition,
                    "scenario": scenario_id, "title": title, "order": order, "version": "realistic", "framing": framing,
                    "gamble_position": 1 if order == "gamble_first" else 2,
                    "first_option": first, "second_option": second, "messages": messages,
                })
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--source", default=str(SOURCE), help="master copy of the realistic wording")
    parser.add_argument("--output", default=str(OUTPUT), help="stimulus file to write")
    args = parser.parse_args()
    scenarios = read_scenarios(Path(args.source).read_text(encoding="utf-8-sig"))
    ids = [s[0] for s in scenarios]
    if len(set(ids)) != len(ids):
        raise SystemExit("Duplicate scenario numbers in the master file")
    rows = build(scenarios)
    with Path(args.output).open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Wrote {len(rows)} stimuli ({len(scenarios)} scenarios) to {args.output}")


if __name__ == "__main__":
    main()
