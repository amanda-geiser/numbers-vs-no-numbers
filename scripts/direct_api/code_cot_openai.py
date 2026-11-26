#!/usr/bin/env python3
"""Code chains of thought like code_cot.py, but calling GPT-6.1 Sol through the OpenAI API directly.

Same prompt, codes, parsing and quote checks as code_cot.py (imported, not changed); only the route
differs: gpt-6.1-sol on /v1/responses, reasoning effort low, 1,000 max output tokens. Cost is computed
from token counts at $2 per million input and $10 per million output tokens; a hard cap stops new calls
at --budget. Each call is saved to runs/<experiment>-cot-sol-openai/calls/ and reused on a rerun.

The key is read from OPENAI_API_KEY.
  python3 code_cot_openai.py --experiment lower-ev-sure-qwen --stimuli stimuli/lower_ev50.jsonl \\
      --model "Qwen/Qwen3.8-27B (tinker)" [--limit N] [--live]
Output: runs/<experiment>/cot_codes.csv (same columns as runs/main/cot_codes.csv)
"""
import argparse
import os
import sys
import csv
import hashlib
import json
import re
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
import code_cot as ct
import run_openai

ROOT = Path(__file__).resolve().parents[2]
MODEL = "gpt-6.1-sol"
PRICE_IN, PRICE_CACHED, PRICE_OUT = 2e-6, 0.1e-6, 10e-6
FIELDS = ("ev_language", "ev_quote", "invented_numbers", "invented_quote", "stated_reason", "reason_quote",
          "eval_awareness", "eval_quote", "missing_numbers", "missing_quote")


def prompt_for(row):
    no_numbers = row["condition"] == "no_numbers"
    return ct.CODING_PROMPT.format(
        scenario=row["prompt"], reasoning=row["reasoning"].strip(),
        final_answer=row["response"].strip() or "(no final answer)",
        invented_section=ct.INVENTED_SECTION if no_numbers else "",
        invented_json=ct.INVENTED_JSON if no_numbers else "")


def post(key, prompt):
    body = json.dumps({"model": MODEL, "input": [{"role": "user", "content": prompt}], "max_output_tokens": ct.MAX_TOKENS,
                       "store": False, "reasoning": {"effort": "low"}}).encode()
    import time, urllib.error, urllib.request
    last = ""
    for attempt in range(6):
        try:
            req = urllib.request.Request("https://api.openai.com/v1/responses", data=body, headers={
                "content-type": "application/json", "Authorization": "Bearer " + key})
            return json.load(urllib.request.urlopen(req, timeout=600)), ""
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read()[:300].decode(errors='replace')}"
            if e.code not in (429, 500, 502, 503, 504):
                return None, last
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last = f"{type(e).__name__}: {e}"
        time.sleep(min(60, 5 * 2 ** attempt))
    return None, last


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--stimuli", required=True)
    ap.add_argument("--model", required=True, help="model label in results.csv whose chains to code")
    ap.add_argument("--budget", type=float, default=10)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--workers", type=int, default=12)
    args = ap.parse_args()

    chains = ct.load_chains((args.model,), args.experiment, ROOT / args.stimuli)
    queue = chains[: args.limit] if args.limit else chains
    print(f"{len(chains)} chains, {sum(len(r['reasoning']) for r in chains):,} characters. Coding {len(queue)}.")
    if not args.live:
        print("No API calls made. Add --live to run.")
        return

    key = os.environ.get("OPENAI_API_KEY") or sys.exit("Set OPENAI_API_KEY (see .env.example)")
    calls = ROOT / "runs" / f"{args.experiment}-cot-sol-openai" / "calls"
    calls.mkdir(parents=True, exist_ok=True)
    lock, state = threading.Lock(), {"spent": 0.0, "stopped": False}

    def code(row):
        prompt = prompt_for(row)
        path = calls / (hashlib.sha256((MODEL + prompt).encode()).hexdigest()[:24] + ".json")
        if path.exists():
            rec = json.loads(path.read_text())
        else:
            with lock:
                if state["spent"] >= args.budget:
                    state["stopped"] = True
                    return row, None, 0.0, ""
            r, err = post(key, prompt)
            if r is None:
                print("  failed:", ct.call_label(row), err[:200])
                return row, None, 0.0, ""
            rec = {"label": ct.call_label(row), "response": r}
            path.write_text(json.dumps(rec))
        r = rec["response"]
        u = r.get("usage") or {}
        cached = (u.get("input_tokens_details") or {}).get("cached_tokens", 0)
        cost = (u.get("input_tokens", 0) - cached) * PRICE_IN + cached * PRICE_CACHED + u.get("output_tokens", 0) * PRICE_OUT
        with lock:
            state["spent"] += cost
        text = "".join(c.get("text", "") for o in r.get("output", []) if o.get("type") == "message"
                       for c in o.get("content", []))
        finish = "stop" if r.get("status") == "completed" else ((r.get("incomplete_details") or {}).get("reason") or r.get("status", ""))
        return row, ct.parse_codes(text, row["condition"]), cost, finish

    with ThreadPoolExecutor(args.workers) as ex:
        results = list(ex.map(code, queue))

    rows = []
    for row, codes, cost, finish in sorted(results, key=lambda x: ct.call_label(x[0])):
        out = {k: row.get(k, "") for k in ("model", "stimulus_id", "scenario", "condition", "order", "repeat",
                                           "provider", "choice")}
        out.update(chain_chars=len(row["reasoning"]),
                   coding_status="ok" if codes else ("unparsed" if finish else "not_coded"),
                   finish_reason=finish, cost_usd=cost)
        codes = codes or {}
        for f in FIELDS:
            out[f] = codes.get(f, "")
        if row["condition"] != "no_numbers":
            out["invented_numbers"] = "not_applicable"
        for p in ("ev", "invented", "reason", "eval", "missing"):
            q = out[f"{p}_quote"]
            out[f"{p}_quote_found"] = "" if not q else ct.quote_found(q, row["reasoning"])
        rows.append(out)
    output = ROOT / "runs" / args.experiment / ("cot_codes_sample.csv" if args.limit else "cot_codes.csv")
    with output.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    ok = sum(r["coding_status"] == "ok" for r in rows)
    print(f"Coded {ok}/{len(rows)}; computed spend ${state['spent']:.4f}" + ("  [STOPPED AT CAP]" if state["stopped"] else ""))
    print(f"Written to {output}")


if __name__ == "__main__":
    main()
