#!/usr/bin/env python3
"""Run a stimulus file on Gemini through the Gemini API directly (generateContent).

Settings follow the main Gemini run: dynamic thinking (thinkingBudget -1), default temperature (not sent), 4,000 max output
tokens, system prompt included (as systemInstruction). The API doesn't report cost, so each call's cost
is computed from its token counts at the main price ($2 per million input tokens, $10 per million
output tokens, thinking included). A hard cap stops new calls once that spend reaches --budget, and
--limit runs the first N trials only. Replies are never retried because of what the model said (a
blocked or empty reply is kept as data); only technical errors (429, 5xx, timeouts) are retried. Resumable.

The key is read from GEMINI_API_KEY.
  python3 run_gemini.py --stimuli stimuli/estimation_50.jsonl --experiment estimation --budget 20 [--limit N]
Output: appends to runs/<experiment>/results.csv (model label "google/gemini-4-argon (gemini)")
"""
import argparse
import os
import sys
import csv
import json
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PRICE_IN, PRICE_OUT = 2e-6, 10e-6  # per token, as in runs/estimation/catalog.json for google/gemini-4-argon
RESERVED = {"id", "condition", "messages", "prompt", "system"}
TAIL = ["model", "repeat", "status", "response", "reasoning", "finish_reason", "n_tokens", "input_tokens",
        "output_tokens", "reasoning_tokens", "cost_usd", "timestamp", "error"]


def body(messages, max_tokens):
    system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
    contents = [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]}
                for m in messages if m["role"] != "system"]
    # Dynamic thinking: without a thinkingConfig the API doesn't think at all, while main (OpenRouter
    # defaults) did reason (encrypted). Thought summaries are saved; main had none.
    b = {"contents": contents, "generationConfig": {"maxOutputTokens": max_tokens,
                                                    "thinkingConfig": {"thinkingBudget": -1, "includeThoughts": True}}}
    if system:
        b["systemInstruction"] = {"parts": [{"text": system}]}
    return json.dumps(b).encode()


def call(key, model, messages, max_tokens):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    data, last = body(messages, max_tokens), ""
    for attempt in range(6):
        try:
            req = urllib.request.Request(url, data=data, headers={"content-type": "application/json",
                                                                  "x-goog-api-key": key})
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
    ap.add_argument("--stimuli", required=True)
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--model", default="gemini-4-argon")
    ap.add_argument("--repeats", type=int, default=5)
    ap.add_argument("--max-tokens", type=int, default=4000)
    ap.add_argument("--budget", type=float, required=True, help="stop starting calls once computed spend reaches this")
    ap.add_argument("--limit", type=int, help="run only the first N missing trials")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()

    key = os.environ.get("GEMINI_API_KEY") or sys.exit("Set GEMINI_API_KEY (see .env.example)")
    label = f"google/{args.model} (gemini)"
    stimuli = [json.loads(l) for l in (ROOT / args.stimuli).read_text().splitlines() if l.strip()]
    run_dir = ROOT / "runs" / args.experiment
    run_dir.mkdir(parents=True, exist_ok=True)
    out = run_dir / "results.csv"
    extra = sorted({k for s in stimuli for k in s} - RESERVED)
    old = list(csv.DictReader(out.open(newline="", encoding="utf-8"))) if out.exists() else []
    fields = list(dict.fromkeys(["stimulus_id", "condition", *extra, *TAIL] + (list(old[0]) if old else [])))
    done = {(r["stimulus_id"], int(r["repeat"])) for r in old if r["model"] == label and r["status"] == "ok"}
    spent = sum(float(r.get("cost_usd") or 0) for r in old if r["model"] == label)
    todo = [(s, r) for r in range(args.repeats) for s in stimuli if (s["id"], r) not in done]
    if args.limit:
        todo = todo[: args.limit]
    print(f"{label}: {len(done)} done, {len(todo)} to collect; computed spend so far ${spent:.4f}; cap ${args.budget:.2f}")

    lock = threading.Lock()
    state = {"spent": spent, "n": 0, "stopped": False}
    rows = []

    def work(item):
        s, rep = item
        with lock:
            if state["spent"] >= args.budget:
                state["stopped"] = True
                return
        r, err = call(key, args.model, s["messages"], args.max_tokens)
        row = {"stimulus_id": s["id"], "condition": s.get("condition", ""), "model": label, "repeat": rep,
               "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), **{k: s[k] for k in extra if k in s}}
        if r is None:
            row.update(status="failed", error=err[:500])
        else:
            cand = (r.get("candidates") or [{}])[0]
            parts = (cand.get("content") or {}).get("parts") or []
            text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
            thought = "\n".join(p.get("text", "") for p in parts if p.get("thought"))
            u = r.get("usageMetadata") or {}
            n_in = u.get("promptTokenCount", 0)
            n_think = u.get("thoughtsTokenCount", 0)
            n_out = u.get("candidatesTokenCount", 0) + n_think
            block = (r.get("promptFeedback") or {}).get("blockReason", "")
            row.update(status="ok", response=text.strip(), reasoning=thought,
                       finish_reason=(cand.get("finishReason") or block or "").lower(),
                       input_tokens=n_in, output_tokens=n_out, reasoning_tokens=n_think, n_tokens=n_out,
                       cost_usd=n_in * PRICE_IN + n_out * PRICE_OUT, error="")
        with lock:
            rows.append(row)
            state["spent"] += float(row.get("cost_usd") or 0)
            state["n"] += 1
            if state["n"] % 50 == 0:
                print(f"  {time.strftime('%H:%M:%S')} {state['n']}/{len(todo)}; computed spend ${state['spent']:.2f}",
                      flush=True)

    with ThreadPoolExecutor(args.workers) as ex:
        list(ex.map(work, todo))

    keys = {(r["stimulus_id"], r["model"], int(r["repeat"])) for r in rows}
    kept = [r for r in old if (r["stimulus_id"], r["model"], int(r["repeat"])) not in keys]
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(kept + rows)
    ok = [r for r in rows if r["status"] == "ok"]
    cost = sum(float(r["cost_usd"] or 0) for r in ok)
    out_tok = [int(r["output_tokens"] or 0) for r in ok]
    print(f"This session: {len(ok)} ok, {len(rows) - len(ok)} failed; computed cost ${cost:.4f}"
          + (f" (${cost / len(ok):.4f} per call; mean output tokens {sum(out_tok) / len(ok):.0f}, max {max(out_tok)})"
             if ok else ""))
    for r in rows:
        if r["status"] == "failed":
            print("  failed:", r["stimulus_id"], r["repeat"], r["error"][:200])
    print(f"Total computed spend for {label}: ${state['spent']:.4f}" + ("  [STOPPED AT CAP]" if state["stopped"] else ""))


if __name__ == "__main__":
    main()
