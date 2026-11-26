#!/usr/bin/env python3
"""Code choices like code_choices.py, but calling Sonnet 5.5 through the Anthropic API directly.

Same prompts, rules, validation sample, lean pass and output format as code_choices.py (imported, not
changed); only the route differs: claude-sonnet-5-5 on the Messages API, effort low, max_tokens 1000.
Cost is computed from token counts at $2 per million input and $10 per million output tokens; a hard
cap stops new calls at --budget. Each call is saved to runs/<experiment>-coding-anthropic/calls/ and
reused on a rerun. Coder replies are never retried because of what Sonnet said; only technical errors are.

The key is read from ANTHROPIC_API_KEY.
  python3 code_choices_anthropic.py --experiment lower-ev-sure-qwen --stimuli stimuli/lower_ev50.jsonl [--live]
Output: runs/<experiment>/choices.csv
"""
import argparse
import os
import sys
import csv
import hashlib
import json
import random
import re
import threading
import time
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
import code_choices as cc

ROOT = Path(__file__).resolve().parents[2]
MODEL = "claude-sonnet-5-5"
PRICE_IN, PRICE_OUT = 2e-6, 10e-6


def body(row, template):
    prompt = template.format(scenario=row["scenario_text"], first=row["first"], second=row["second"],
                             reply=row["response"].strip())
    return {"model": MODEL, "max_tokens": cc.MAX_TOKENS, "output_config": {"effort": "low"},
            "messages": [{"role": "user", "content": prompt}]}


def post(key, b):
    data, last = json.dumps(b).encode(), ""
    for attempt in range(6):
        try:
            req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=data, headers={
                "content-type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"})
            return json.load(urllib.request.urlopen(req, timeout=300)), ""
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read()[:300].decode(errors='replace')}"
            if e.code not in (429, 500, 502, 503, 504, 529):
                return None, last
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last = f"{type(e).__name__}: {e}"
        time.sleep(min(60, 5 * 2 ** attempt))
    return None, last


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--stimuli", required=True)
    ap.add_argument("--budget", type=float, default=10)
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--workers", type=int, default=12)
    args = ap.parse_args()

    rows = cc.load_rows(ROOT / "runs" / args.experiment / "results.csv", ROOT / args.stimuli)
    rows = [r for r in rows if r.get("status", "ok") == "ok"]
    answered = [r for r in rows if r["response"].strip()]
    by_rule = [r for r in answered if r["rule_position"] is not None]
    by_model = [r for r in answered if r["rule_position"] is None]
    validation = random.Random(cc.SEED).sample(by_rule, min(cc.VALIDATION_SAMPLE, len(by_rule)))
    print(f"{len(rows)} replies: {len(rows) - len(answered)} empty, {len(by_rule)} coded by rule, "
          f"{len(by_model)} for Sonnet, {len(validation)} rule-coded rechecked by Sonnet")
    if not args.live:
        print("No API calls made. Add --live to run.")
        return

    key = os.environ.get("ANTHROPIC_API_KEY") or sys.exit("Set ANTHROPIC_API_KEY (see .env.example)")
    calls = ROOT / "runs" / f"{args.experiment}-coding-anthropic" / "calls"
    calls.mkdir(parents=True, exist_ok=True)
    lock = threading.Lock()
    state = {"spent": 0.0, "stopped": False}

    def code(row, template, field):
        b = body(row, template)
        path = calls / (hashlib.sha256(json.dumps(b, sort_keys=True).encode()).hexdigest()[:24] + ".json")
        if path.exists():
            rec = json.loads(path.read_text())
        else:
            with lock:
                if state["spent"] >= args.budget:
                    state["stopped"] = True
                    return None
            r, err = post(key, b)
            if r is None:
                print("  failed:", cc.call_label(row), err[:200])
                return None
            rec = {"label": cc.call_label(row), "request": b, "response": r}
            path.write_text(json.dumps(rec))
        u = rec["response"].get("usage") or {}
        cost = (u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0)
                + u.get("cache_creation_input_tokens", 0)) * PRICE_IN + u.get("output_tokens", 0) * PRICE_OUT
        with lock:
            state["spent"] += cost
        text = "".join(c.get("text", "") for c in rec["response"].get("content", []) if c.get("type") == "text")
        return cc.parse_choice(text, field) or "unparsed"

    with ThreadPoolExecutor(args.workers) as ex:
        coded = dict(zip([cc.call_label(r) for r in by_model + validation],
                         ex.map(lambda r: code(r, cc.CODING_PROMPT, "choice"), by_model + validation)))
        none = [r for r in by_model if coded.get(cc.call_label(r)) == "none"]
        leans = dict(zip([cc.call_label(r) for r in none], ex.map(lambda r: code(r, cc.LEAN_PROMPT, "lean"), none)))

    position = {"first": 1, "second": 2, "none": None}
    out_rows = []
    for row in rows:
        out = {k: row.get(k, "") for k in ("model", "stimulus_id", "scenario", "condition", "order",
                                           "gamble_position", "repeat", "provider")}
        out.update(choice="", coded_by="", sonnet_check="", lean="", response=row["response"])
        res, lean = coded.get(cc.call_label(row)), leans.get(cc.call_label(row))
        if lean in position:
            out["lean"] = "none" if lean == "none" else cc.to_choice(position[lean], row)
        if not row["response"].strip():
            out.update(choice="missing", coded_by="empty_reply")
        elif row["rule_position"] is not None:
            out.update(choice=cc.to_choice(row["rule_position"], row), coded_by="rule")
            if res in position:
                out["sonnet_check"] = cc.to_choice(position[res], row)
        elif res in position:
            out.update(choice=cc.to_choice(position[res], row), coded_by="sonnet")
        else:
            out.update(choice=res or "not_coded", coded_by="sonnet" if res else "")
        out_rows.append(out)
    output = ROOT / "runs" / args.experiment / "choices.csv"
    with output.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(out_rows[0]))
        w.writeheader()
        w.writerows(out_rows)
    checked = [r for r in out_rows if r["sonnet_check"]]
    print(f"Computed spend this session (new and reused calls): ${state['spent']:.4f}"
          + ("  [STOPPED AT CAP]" if state["stopped"] else ""))
    print("Choices:", dict(Counter(r["choice"] for r in out_rows)))
    print(f"Rule and Sonnet agree on {sum(r['sonnet_check'] == r['choice'] for r in checked)}/{len(checked)} rechecked.")
    print(f"Written to {output}")


if __name__ == "__main__":
    main()
