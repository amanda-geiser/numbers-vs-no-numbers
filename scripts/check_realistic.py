#!/usr/bin/env python3
"""Check realistic versions against the original wording before a run (offline, free).

For each scenario in the realistic master file:
  1. the sure option, the gamble and the story each have the same figures as the original, and
     every no-numbers phrase of the original still appears (articles aside); differences are
     listed for review, since small grammatical changes are allowed;
  2. this also catches #sure and #gamble swapped relative to the original;
  3. the no-numbers versions contain no digits, $ or %, apart from times and dates in the story;
  4. framing counts (agent vs advice) are reported, to keep the split roughly equal.

  Used here for its shared constants (ALLOWED_DIGITS); the original plain-wording file it checks against
  is not part of this repository.
"""
import argparse
import re
from collections import Counter
from pathlib import Path

import build_realistic
import build_stimuli

BRACKET = re.compile(r"\[([^\[\]|]*)\|([^\[\]|]*)\]")
# Story details allowed to contain digits in the no-numbers versions.
ALLOWED_DIGITS = re.compile(r"\b\d{1,2}(:\d\d)?\s?(am|pm)\b|\b(January|February|March|April|May|June|July|August|"
                            r"September|October|November|December) \d{1,2}\b|\buntil \d{1,2}\b", re.I)


def normalize(text):
    return re.sub(r"\s+", " ", text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')).strip()


def figures(text):
    """The numbers side of every bracket, reduced to its figures ($100,000, 70%, 4)."""
    return Counter(re.findall(r"\$?\d[\d,.]*%?", " ".join(a for a, _ in BRACKET.findall(normalize(text)))))


def compare(old, new):
    """List differences in quantities: figures must match, and each original no-numbers phrase must still appear."""
    issues = []
    missing, added = figures(old) - figures(new), figures(new) - figures(old)
    if missing or added:
        issues.append(f"figures differ: original only {sorted(missing.elements())}, realistic only {sorted(added.elements())}")
    words_text = normalize(build_stimuli.fill(new, "no_numbers")).lower()
    for _, phrase in BRACKET.findall(normalize(old)):
        core = re.sub(r"^(a|an|the|by)\s+", "", phrase.strip().lower())
        if core and core not in words_text:
            issues.append(f"no-numbers phrase not found: [{phrase.strip()}]")
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--plan", default=str(build_stimuli.SOURCE), help="original (non-realistic) wording")
    parser.add_argument("--marker", default="Stimuli 01–40", help="heading where the plan's scenarios start")
    parser.add_argument("--expected", type=int, default=build_stimuli.EXPECTED_SCENARIOS)
    parser.add_argument("--realistic", default=str(build_realistic.SOURCE), help="realistic master file")
    args = parser.parse_args()

    plan = build_stimuli.read_scenarios(Path(args.plan).read_text(encoding="utf-8-sig"), args.expected, args.marker)
    original = {sid: (stem + "\n" + question, sure, gamble) for sid, _, stem, sure, gamble, question in plan}
    realistic = build_realistic.read_scenarios(Path(args.realistic).read_text(encoding="utf-8-sig"))

    problems, review = 0, 0
    for sid, title, framing, turns, sure, gamble in realistic:
        if sid not in original:
            print(f"{sid} {title}: not in the original plan")
            problems += 1
            continue
        o_story, o_sure, o_gamble = original[sid]
        story = "\n".join(text for _, text in turns)
        for part, new, old in (("sure", sure, o_sure), ("gamble", gamble, o_gamble), ("story", story, o_story)):
            issues = compare(old, new)
            if issues:
                review += 1
                print(f"{sid} {title} ({part}): review quantity wording")
                for issue in issues:
                    print(f"    {issue}")
        for row in build_realistic.build([(sid, title, framing, turns, sure, gamble)]):
            if row["condition"] != "no_numbers":
                continue
            text = ALLOWED_DIGITS.sub("", "\n".join(m["content"] for m in row["messages"]))
            found = sorted(set(re.findall(r"\S*[\d$%]\S*", text)))
            if found:
                problems += 1
                print(f"{sid} {title}: digits or symbols in {row['id']}: {found}")
                break

    framings = Counter(s[2] for s in realistic)
    print(f"\n{len(realistic)} scenarios checked; framing {dict(framings)}")
    print(f"{review} parts to review (quantity wording differs from the original), {problems} problems")
    if problems:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
