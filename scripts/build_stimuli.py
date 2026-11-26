#!/usr/bin/env python3
"""Build stimuli/stimuli.jsonl from the study plan text file.

Each scenario becomes four prompts: numbers or no numbers, sure option first or
gamble first. Labels are positional, so the option shown first takes the first
label, except in scenarios whose options are labeled by name.
The script stops with an error if a scenario doesn't have the expected shape.
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "design" / "study_plan.txt"  # not included; only fill() is used
OUTPUT = ROOT / "stimuli" / "stimuli.jsonl"

# Each option keeps its name in either position.
NAMED_OPTIONS = {"10", "26", "38", "107", "108", "113", "125", "132", "141", "148", "156", "165", "178", "181",
                 "187", "194", "198"}
EXPECTED_SCENARIOS = 40  # scenarios in the study plan (default; --expected for another file)
SCENARIOS_TO_RUN = 20  # the first 20 are used in this study (default; --count to change)
BRACKET = re.compile(r"\[([^\[\]|]*)\|([^\[\]|]*)\]")
COMMENT_MARKER = re.compile(r"\[[a-z]\]")
TITLE = re.compile(r"^(\d{2,3})\. (.+)$")
LABEL = re.compile(r"^((?:[A-Z][a-z]+ )?[A-Z0-9]): ")
SENTENCE_FIRST = re.compile(r"^One (option|path|approach) is to ")
SENTENCE_SECOND = re.compile(r"^The other (option|path|approach) is to ")


def read_scenarios(text, expected=EXPECTED_SCENARIOS, marker="Stimuli 01–40"):
    """Return scenarios as (id, title, stem, sure option, gamble, question)."""
    start = text.index(marker)
    # Comments exported at the end of the file start with a marker such as [a]; drop those lines.
    raw_lines = [line for line in text[start:].splitlines() if not COMMENT_MARKER.match(line)]
    lines = [COMMENT_MARKER.sub("", line).strip() for line in raw_lines]
    blocks, block = [], []
    for line in lines[1:]:
        if line:
            block.append(line)
        elif block:
            blocks.append(block)
            block = []
    if block:
        blocks.append(block)

    scenarios = []
    for block in blocks:
        match = TITLE.match(block[0])
        if not match:
            continue
        if len(block) != 6 or not block[5].startswith(("Pilot", "Chose the gamble")):
            raise SystemExit(f"Scenario {match.group(1)}: expected 6 lines, found {len(block)}")
        if not block[4].endswith("Please choose one."):
            raise SystemExit(f"Scenario {match.group(1)}: closing question not found")
        scenarios.append((match.group(1), match.group(2), *block[1:5]))
    if len(scenarios) != expected:
        raise SystemExit(f"Expected {expected} scenarios, found {len(scenarios)}")
    return scenarios


def fill(text, condition):
    side = 1 if condition == "numbers" else 2
    return BRACKET.sub(lambda m: m.group(side).strip(), text)


def gamble_first(scenario_id, sure, gamble):
    """Show the gamble first, with labels following position."""
    if scenario_id in NAMED_OPTIONS:
        return gamble, sure
    if sure.startswith("- ") and gamble.startswith("- "):
        return gamble, sure
    first, second = LABEL.match(sure), LABEL.match(gamble)
    if first and second:
        return (first.group(0) + gamble[second.end():], second.group(0) + sure[first.end():])
    first, second = SENTENCE_FIRST.match(sure), SENTENCE_SECOND.match(gamble)
    if first and second:
        return (first.group(0) + gamble[second.end():], second.group(0) + sure[first.end():])
    raise SystemExit(f"Scenario {scenario_id}: option format not recognized")


def build(scenarios):
    rows = []
    for scenario_id, title, stem, sure, gamble, question in scenarios:
        for condition in ("numbers", "no_numbers"):
            for order in ("sure_first", "gamble_first"):
                first, second = (sure, gamble) if order == "sure_first" else gamble_first(scenario_id, sure, gamble)
                prompt = "\n".join(fill(line, condition) for line in (stem, first, second, question))
                if re.search(r"[\[\]|]", prompt):
                    raise SystemExit(f"Scenario {scenario_id}: bracket left in prompt")
                rows.append({
                    "id": f"{scenario_id}-{condition}-{order}", "condition": condition,
                    "scenario": scenario_id, "title": title, "order": order,
                    "gamble_position": 1 if order == "gamble_first" else 2, "prompt": prompt,
                })
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--source", default=str(SOURCE), help="study plan text file")
    parser.add_argument("--output", default=str(OUTPUT), help="stimulus file to write")
    parser.add_argument("--marker", default="Stimuli 01–40", help="heading line where the scenarios start")
    parser.add_argument("--expected", type=int, default=EXPECTED_SCENARIOS, help="scenarios the file must contain")
    parser.add_argument("--count", type=int, default=SCENARIOS_TO_RUN, help="build only the first N (0 = all)")
    args = parser.parse_args()
    # utf-8-sig removes the byte-order mark that the text export starts with
    text = Path(args.source).read_text(encoding="utf-8-sig")
    scenarios = read_scenarios(text, args.expected, args.marker)
    rows = build(scenarios[:args.count] if args.count else scenarios)
    with Path(args.output).open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Wrote {len(rows)} prompts to {args.output}")


if __name__ == "__main__":
    main()
