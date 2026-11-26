#!/usr/bin/env python3
"""Run a stimulus file on an open-weights model through Tinker (Qwen3.8-27B by default).

Each stimulus's messages (system prompt included) go through the tinker_cookbook renderer, and
--repeats replies are sampled per stimulus in one call (num_samples). Settings follow the main Qwen
run as closely as Tinker allows: reasoning on (renderer qwen3_8_medium_reasoning), 16,000 max tokens,
temperature 1.0. Replies are never retried because of what the model said; a cut-off reply is kept
and marked finish_reason = length. Resumable: rerun to fill in missing trials.

Usage (needs the tinker and tinker_cookbook packages; the key is read from TINKER_API_KEY):
  python3 scripts/direct_api/run_tinker.py --stimuli stimuli/estimation_50.jsonl --experiment estimation [--limit N]
Output: runs/<experiment>/results.csv (same columns parse_estimates.py reads; model label "<base model> (tinker)")
"""
import argparse
import os
import sys
import csv
import json
import time
from pathlib import Path

import tinker
from tinker import types
from tinker_cookbook import renderers, tokenizer_utils

ROOT = Path(__file__).resolve().parents[2]
RESERVED = {"id", "condition", "messages", "prompt", "system"}
FIELDS_TAIL = ["model", "repeat", "status", "response", "reasoning", "finish_reason", "n_tokens", "timestamp", "error"]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--stimuli", required=True)
    parser.add_argument("--experiment", required=True)
    parser.add_argument("--base-model", default="Qwen/Qwen3.8-27B")
    parser.add_argument("--renderer", default="qwen3_8_medium_reasoning")
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--max-tokens", type=int, default=16000)
    parser.add_argument("--temperature", type=float, default=1.0)
    parser.add_argument("--limit", type=int, help="first N stimuli only (a smoke test)")
    args = parser.parse_args()

    stimuli = [json.loads(l) for l in (ROOT / args.stimuli).read_text().splitlines() if l.strip()][: args.limit]
    run_dir = ROOT / "runs" / args.experiment
    run_dir.mkdir(parents=True, exist_ok=True)
    out = run_dir / "results.csv"
    model = f"{args.base_model} (tinker)"
    extra = sorted({k for s in stimuli for k in s} - RESERVED)
    fields = ["stimulus_id", "condition", *extra, *FIELDS_TAIL]
    (run_dir / "tinker_settings.json").write_text(json.dumps(
        {k: v for k, v in vars(args).items() if k != "limit"} | {"model_label": model}, indent=1))

    done = set()
    if out.exists():
        done = {(r["stimulus_id"], int(r["repeat"])) for r in csv.DictReader(out.open(newline="", encoding="utf-8"))
                if r["status"] == "ok"}
    todo = [(s, [r for r in range(args.repeats) if (s["id"], r) not in done]) for s in stimuli]
    todo = [(s, reps) for s, reps in todo if reps]
    print(f"{model}: {len(done)} done, {sum(len(r) for _, r in todo)} to collect")

    tokenizer = tokenizer_utils.get_tokenizer(args.base_model)
    renderer = renderers.get_renderer(args.renderer, tokenizer)
    params = types.SamplingParams(max_tokens=args.max_tokens, temperature=args.temperature,
                                  stop=renderer.get_stop_sequences())
    client = tinker.ServiceClient().create_sampling_client(base_model=args.base_model)

    chunk_size = 50
    for start in range(0, len(todo), chunk_size):
        chunk = todo[start:start + chunk_size]
        futures = [client.sample(renderer.build_generation_prompt(s["messages"]), sampling_params=params,
                                 num_samples=len(reps)) for s, reps in chunk]
        rows = []
        for (s, reps), fut in zip(chunk, futures):
            base = {"stimulus_id": s["id"], "condition": s.get("condition", ""), "model": model,
                    **{k: s[k] for k in extra if k in s}}
            try:
                seqs = fut.result().sequences
            except Exception as e:  # a technical failure: left as failed, filled in by a rerun
                rows += [dict(base, repeat=r, status="failed", error=str(e)[:500],
                              timestamp=time.strftime("%Y-%m-%d %H:%M:%S")) for r in reps]
                print(f"  error on {s['id']}: {str(e)[:200]}")
                continue
            for r, seq in zip(reps, seqs):
                message, _ = renderer.parse_response(seq.tokens)
                content = message["content"]
                thinking = "" if isinstance(content, str) else "".join(
                    c.get("thinking", "") for c in content if c.get("type") == "thinking")
                rows.append(dict(base, repeat=r, status="ok", response=renderers.get_text_content(message).strip(),
                                 reasoning=thinking, n_tokens=len(seq.tokens),
                                 finish_reason="length" if len(seq.tokens) >= args.max_tokens else "stop",
                                 timestamp=time.strftime("%Y-%m-%d %H:%M:%S"), error=""))
        # Keep earlier ok rows, replace failed ones that now have a reply.
        old = list(csv.DictReader(out.open(newline="", encoding="utf-8"))) if out.exists() else []
        new_keys = {(r["stimulus_id"], int(r["repeat"])) for r in rows}
        old = [r for r in old if (r["stimulus_id"], int(r["repeat"])) not in new_keys]
        with out.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            w.writerows(old + rows)
        print(f"{time.strftime('%H:%M:%S')} | {min(start + chunk_size, len(todo))}/{len(todo)} stimuli")

    rows = list(csv.DictReader(out.open(newline="", encoding="utf-8")))
    print(f"Done: {sum(r['status'] == 'ok' for r in rows)} ok, {sum(r['status'] == 'failed' for r in rows)} failed, "
          f"{sum(r['finish_reason'] == 'length' for r in rows)} cut off at {args.max_tokens} tokens -> {out}")


if __name__ == "__main__":
    main()
