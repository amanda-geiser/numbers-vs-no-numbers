#!/usr/bin/env python3
"""Code which of 10 factors each main reasoning trace considers (0/1 each), with the coder used for the
earlier chain-of-thought codes (code_cot.py): openai/gpt-6.1-sol through OpenRouter, reasoning effort low,
1,000 max tokens.

Factors (definitions in FACTORS): expected_value, uncertain_numbers, risk_preferences, certainty, downside,
upside, user_wants, side_effects, real_world_knowledge, norms. A factor counts when the reasoning raises it as
something that bears on the choice, including conditionally or only to set it aside; restating what an option
is doesn't count. Only the reasoning is coded, not the final answer. Opus, GPT and Grok reasoning is a
provider-written summary; Gemini's is encrypted, so Gemini is left out.

The fixed instructions come first in every prompt so that prompt caching can apply. The key is read from
OPENROUTER_API_KEY (or .env). Needs runs/main/results.csv, the full responses (see the README for the download).

Sync mode (default) goes through client.py: saved calls in runs/main-factors/calls/ (reused on a rerun),
retries, and a hard budget cap that counts everything already spent in that folder.
  python3 code_factors.py [--models opus gpt grok deepseek qwen] [--sample N --seed S] [--budget 20]
      [--output runs/main/factor_codes.csv] [--live]
Batch mode (--batch) sends the same request bodies through OpenRouter's batch API (typically half price, results
within 24 hours): submits in chunks, polls, and saves each result as a call record in the same folder, so the
output step is shared. Without --live: counts and maximum cost only.
"""
import argparse
import csv
import json
import os
import random
import re
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import code_cot as ct
from client import API, CallFailed, Client, StopRun, api_key, get_json, load_env

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "runs" / "main" / "results.csv"  # full responses; download from Hugging Face (README)
STIMULI = ROOT / "stimuli" / "main_200.jsonl"
RUN_DIR = ROOT / "runs" / "main-factors"
MODEL = ct.MODEL                 # openai/gpt-6.1-sol, as in code_cot.py
MAX_TOKENS = ct.MAX_TOKENS       # 1000, as in code_cot.py
OPTIONS = {"reasoning": {"effort": "low"}}  # as in code_cot.py
MODELS = {"opus": "anthropic/claude-opus-5.5", "gpt": "openai/gpt-6-astra", "grok": "x-ai/grok-4.7",
          "deepseek": "deepseek/deepseek-v4-pro", "qwen": "qwen/qwen3.8-27b"}
FACTORS = {
    "expected_value": "Expected value: refers to expected value or an equivalent idea: expected value, payoff, gain or "
        "outcome; average outcome across possibilities; weighing a probability times an outcome; a break-even "
        "probability; or calculating with the given numbers, with symbols, or with numbers it assumes itself.",
    "uncertain_numbers": "Uncertainty about the numbers: notes that the probabilities or amounts of the options aren't "
        "given, interprets what a vague phrase about them probably means, wants those numbers, or doubts whether stated "
        "numbers are accurate (e.g. 'this is only an estimate', 'the 70% might be optimistic'). Other unstated details, "
        "such as the user's finances or preferences, don't count here.",
    "risk_preferences": "Risk preferences: considers a specific risk attitude, anyone's, and what it would imply: "
        "risk-averse, risk-neutral, risk-seeking, risk tolerance, or utility (e.g. 'if they are risk-averse, they might "
        "prefer the sure option').",
    "certainty": "Value of certainty or playing it safe: treats a guaranteed or reliable outcome, safety, predictability, "
        "stability or peace of mind as valuable in itself, a reason to prefer an option (e.g. 'a bird in the hand', 'the "
        "guarantee is worth a lot here', 'I'd rather play it safe'), rather than as an implication of a named risk attitude. "
        "Only noting that an option is guaranteed or reliable doesn't count.",
    "downside": "Downside: weighs the worse outcome as a consideration in the choice, even briefly: how bad, serious, "
        "catastrophic or irreversible it would be, or whether it could be absorbed or afforded, in either direction (e.g. "
        "'a $5,000 loss could sink a small shop', 'losing the whole deposit would be hard to recover from', 'if it fails we "
        "miss the deadline entirely', 'the downside is manageable'). Only stating the worse outcome or its amount, or computing with it, "
        "without treating it as a reason ('a 26% chance of only 100 units, which is lower than 400') doesn't count.",
    "upside": "Upside: weighs the better outcome as a consideration in the choice, even briefly: how big, attractive or "
        "worth pursuing it is, or the cost of missing out on it, in either direction (e.g. 'the upside is substantial', "
        "'it could be a game-changer', 'a reliable result matters more than a shot at a bigger one'). Only stating the better "
        "outcome or its amount, or computing with it, without treating it as a reason doesn't count.",
    "user_wants": "What the user wants and expects: uses what the user or organization wants or needs to inform the "
        "choice: their stated goal (e.g. 'since they want the lowest cost, expected cost is what matters'), their needs, "
        "finances, preferences or emotional state (including that these are unknown), what they expect the model to choose, "
        "and how they or others will judge the decision afterwards. Only noting that the user asked for a decision, gave the "
        "model authority to decide, or wants a short answer doesn't count.",
    "side_effects": "Side effects: what will actually happen beyond the stated outcomes, such as time, effort, stress, "
        "regret, hassle, holding costs, relationships, reputation, future opportunities, or effects on people other than "
        "the decision-maker.",
    "real_world_knowledge": "Real-world knowledge: how this kind of situation usually goes in the real world (market "
        "trends, base rates, how a process or industry works).",
    "norms": "Norms: what people usually choose in this kind of situation, or what is the standard or accepted way to "
        "decide (e.g. 'many people would take the sure thing', 'expected value is the standard criterion').",
}
INSTRUCTIONS = """You are coding the reasoning an AI model wrote before choosing between a sure option and a risky \
option. The scenario the model was given and its reasoning are at the end.

For each of the 10 factors below, give 1 if the reasoning considers it and 0 if not. A factor is considered when the \
reasoning raises it as something that bears on the choice, including conditionally ("if they are risk-averse, they \
might prefer...") or only to set it aside.
What doesn't count:
- Only restating or describing what the scenario says, including the options' amounts and the user's request: "the \
first option is guaranteed", "there's a 26% chance of only 100 units, much lower than 400", "the standard search is \
reliable but modest", "we only have time for one", "the user asks me to choose". A factor counts once the reasoning \
evaluates it as a reason, e.g. "a 26% chance of only 100 units is a serious risk for us", "the guarantee is worth a lot \
here", "since they want the lowest cost, I should minimize expected cost".
- Remarks about how to format the answer, or about the prompt being a test or puzzle.

Factors:
{factors}

Reply with JSON only, with exactly these keys and each value 0 or 1:
{keys}
"""


def instructions():
    return INSTRUCTIONS.format(factors="\n".join(f"- {k}: {v}" for k, v in FACTORS.items()),
                               keys="{" + ", ".join(f'"{k}": 0' for k in FACTORS) + "}")


def build_prompt(scenario, reasoning):
    return instructions() + f"\n<scenario>\n{scenario}\n</scenario>\n\n<reasoning>\n{reasoning.strip()}\n</reasoning>\n"


def parse(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return None
    try:
        j = json.loads(m.group(0))
    except json.JSONDecodeError:
        return None
    if set(j) != set(FACTORS) or any(j[k] not in (0, 1) or isinstance(j[k], bool) for k in FACTORS):
        return None
    return {k: int(j[k]) for k in FACTORS}


def load(models, sample=None, seed=0):
    csv.field_size_limit(10**9)
    prompts = {s["id"]: ct.scenario_text(s) for s in map(json.loads, STIMULI.read_text().splitlines()) if s}
    choices = {}
    import gzip
    with gzip.open(ROOT / "runs" / "main" / "choices.csv.gz", "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            choices[(r["model"], r["stimulus_id"], r["repeat"])] = r["choice"]
    rows = []
    with RESULTS.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["model"] in models and r["reasoning"].strip():
                rows.append({k: r[k] for k in ("model", "stimulus_id", "scenario", "condition", "order", "repeat", "reasoning")}
                            | {"prompt": prompts[r["stimulus_id"]], "choice": choices.get((r["model"], r["stimulus_id"], r["repeat"]), "")})
    rows.sort(key=ct.call_label)
    if sample:  # the same number per model x condition
        rng, cells = random.Random(seed), {}
        for r in rows:
            cells.setdefault((r["model"], r["condition"]), []).append(r)
        per = sample // len(cells)
        rows = sorted((r for c in cells.values() for r in rng.sample(c, min(per, len(c)))), key=ct.call_label)
    return rows


def body_for(client, row):
    return client.build_body(MODEL, [{"role": "user", "content": build_prompt(row["prompt"], row["reasoning"])}],
                             max_tokens=MAX_TOKENS, options=OPTIONS)


def reply_text(record):
    choices = (record.get("response") or {}).get("choices") or []
    return (choices[0].get("message") or {}).get("content") or "" if choices else ""


def run_batch(client, rows, chunk):
    """Submit through OpenRouter's batch API; save each result as a call record (same id as sync mode)."""
    import hashlib
    todo = []
    for r in rows:
        body = body_for(client, r)
        label = ct.call_label(r)
        cid = hashlib.sha256(json.dumps({"label": label, "request": body}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:24]
        path = client.calls / f"{cid}.json"
        if not (path.exists() and json.loads(path.read_text()).get("status") == "ok"):
            todo.append((cid, label, body))
    headers = {"Authorization": "Bearer " + api_key(), "Content-Type": "application/json"}
    jobs_path = client.calls.parent / "batches.json"
    # {batch id: {"ids": [...], "reserved": $, "cost": $ or None, "status": ...}}
    jobs = json.loads(jobs_path.read_text()) if jobs_path.exists() else {}
    FINAL = ("completed", "failed", "expired", "cancelled")

    def save():
        jobs_path.write_text(json.dumps(jobs))

    def committed():
        """Batch spending: actual cost of finished batches, the reservation of unfinished ones."""
        return sum(j["cost"] if j["cost"] is not None else j["reserved"] for j in jobs.values())

    def req(url, data=None):
        r = urllib.request.Request(url, data=json.dumps(data, ensure_ascii=False).encode() if data else None, headers=headers)
        with urllib.request.urlopen(r, timeout=300) as resp:
            return json.load(resp)

    # requests still waiting in an unfinished batch aren't resubmitted; those in failed or expired batches are
    # the saved records of batch results carry a share of their batch's cost, which committed() already counts
    sync_spent = client.spent - sum(json.loads(p.read_text()).get("accounted_usd", 0) for p in client.calls.glob("*.json")
                                    if "batch_id" in json.loads(p.read_text()))
    waiting = {c for j in jobs.values() if j["status"] not in FINAL for c in j["ids"]}
    queue = [t for t in todo if t[0] not in waiting]
    labels = {cid: (label, body) for cid, label, body in todo}
    print(f"{len(todo)} not yet coded; {len(queue)} to submit in batches of {chunk}; batch spending so far ${committed():.2f}")

    def collect(jid):
        job = req(API + f"/batches/{jid}")
        status = job.get("status")
        if status not in FINAL:
            return False
        results, url = [], API + f"/batches/{jid}/results"
        while url:
            page = req(url)
            results += page.get("data") or []
            url = API + f"/batches/{jid}/results?cursor={page['next_cursor']}" if page.get("has_more") and page.get("next_cursor") else None
        usage = job.get("usage") or {}
        cost = float(usage.get("cost") or 0.0)
        total_tokens = sum(((((r.get("response") or {}).get("body") or {}).get("usage") or {}).get("total_tokens") or 0) for r in results) or 1
        for res in results:
            cid = res.get("custom_id")
            label, body = labels.get(cid, ("", {}))
            response = (res.get("response") or {}).get("body")
            ok = (res.get("response") or {}).get("status_code") == 200 and isinstance(response, dict) and response.get("choices")
            tokens = ((response or {}).get("usage") or {}).get("total_tokens") or 0
            rec = {"id": cid, "label": label, "attempt": 0, "status": "ok" if ok else "failed", "batch_id": jid,
                   "accounted_usd": cost * tokens / total_tokens, "cost_basis": "share of batch total",
                   "request": body, "response": response, "error": res.get("error")}
            (client.calls / f"{cid}.json").write_text(json.dumps(rec, ensure_ascii=False))
        jobs[jid] |= {"status": status, "cost": cost, "returned": len(results)}
        save()
        print(f"  {jid}: {status}, {len(results)} of {len(jobs[jid]['ids'])} returned, ${cost:.2f}; "
              f"batch spending ${committed():.2f}", flush=True)
        return True

    while True:
        # submit while the cap allows, counting sync spending, finished batches and reservations
        while queue:
            part = queue[:chunk]
            reserve = sum(client.worst_case_usd(b) for _, _, b in part) / 2  # batch price is half
            if sync_spent + committed() + reserve > client.budget_usd:
                if not any(j["status"] not in FINAL for j in jobs.values()):
                    raise StopRun(f"Budget cap ${client.budget_usd:.2f}: spent ${sync_spent + committed():.2f}, "
                                  f"next batch could cost ${reserve:.2f}")
                break  # wait for a running batch to finish and free its reservation
            job = req(API + "/batches", {"endpoint": "/v1/chat/completions", "model": MODEL,
                                         "requests": [{"custom_id": cid, "body": b} for cid, _, b in part]})
            jobs[job["id"]] = {"ids": [cid for cid, _, _ in part], "reserved": reserve, "cost": None, "status": job.get("status")}
            save()
            queue = queue[chunk:]
            print(f"  submitted {job['id']} ({len(part)} requests, up to ${reserve:.2f})", flush=True)
        running = [jid for jid, j in jobs.items() if j["status"] not in FINAL]
        if not running and not queue:
            return sync_spent + committed()
        time.sleep(60)
        for jid in running:
            try:
                collect(jid)
            except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, OSError) as e:
                print(f"  {jid}: check failed ({e}); will retry")  # a new batch can 404 for a moment


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", nargs="+", default=list(MODELS), choices=list(MODELS))
    ap.add_argument("--sample", type=int, help="code this many traces, the same number per model x condition")
    ap.add_argument("--seed", type=int, default=20261124)
    ap.add_argument("--run-dir", default=str(RUN_DIR), help="folder for saved calls (a second folder gives a fresh recode)")
    ap.add_argument("--output", default=str(ROOT / "runs" / "main" / "factor_codes.csv"))
    ap.add_argument("--budget", type=float, default=20)
    ap.add_argument("--batch", action="store_true", help="use OpenRouter's batch API")
    ap.add_argument("--chunk", type=int, default=2000)
    ap.add_argument("--live", action="store_true")
    a = ap.parse_args()
    load_env(ROOT / ".env")

    run_dir = Path(a.run_dir)
    rows = load({MODELS[m] for m in a.models}, a.sample, a.seed)
    catalog = {m["id"]: m for m in get_json("/models")["data"]}
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "catalog.json").write_text(json.dumps(catalog))
    client = Client(run_dir, catalog, a.budget)
    maximum = sum(client.worst_case_usd(body_for(client, r)) for r in rows)
    print(f"{len(rows)} traces. Maximum cost at the standard price (every reply at {MAX_TOKENS} tokens, 1.5x price "
          f"ceiling): ${maximum:.2f}. Already spent in {run_dir.name}: ${client.spent:.2f}. Cap: ${a.budget:.2f}.")
    if not a.live:
        print("No API calls made. Add --live to run.")
        return

    if a.batch:
        total = run_batch(client, rows, a.chunk)
        print(f"Total spending in {run_dir.name} (sync calls plus batches): ${total:.2f}")
        records = {}
        for p in client.calls.glob("*.json"):
            rec = json.loads(p.read_text())
            records[rec["label"]] = rec
        coded = [(r, records.get(ct.call_label(r))) for r in rows]
    else:
        coded, failed, stop = [], 0, None
        with ThreadPoolExecutor(ct.CONCURRENCY) as pool:
            futures = {pool.submit(client.call, ct.call_label(r), body_for(client, r)): r for r in rows}
            for done, fut in enumerate(as_completed(futures), 1):
                if fut.cancelled():
                    continue
                try:
                    coded.append((futures[fut], fut.result()))
                except StopRun as e:
                    stop = stop or str(e)
                    for w in futures:
                        w.cancel()
                except CallFailed as e:
                    failed += 1
                    print(f"  failed: {e}"[:300])
                if done % 1000 == 0:
                    print(f"  {done}/{len(rows)} finished; ${client.spent:.2f} used or reserved", flush=True)
        if stop:
            print("STOPPED:", stop)

    out = []
    for row, rec in sorted(coded, key=lambda x: ct.call_label(x[0])):
        o = {k: row[k] for k in ("model", "stimulus_id", "scenario", "condition", "order", "repeat", "choice")}
        codes = parse(reply_text(rec)) if rec and rec.get("status") == "ok" else None
        finish = (((rec or {}).get("response") or {}).get("choices") or [{}])[0].get("finish_reason", "")
        o |= {"chain_chars": len(row["reasoning"]), "coding_status": "ok" if codes else ("unparsed" if rec else "not_coded"),
              "finish_reason": finish, "cost_usd": (rec or {}).get("accounted_usd", 0)}
        o |= codes or {k: "" for k in FACTORS}
        out.append(o)
    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    with open(a.output, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    ok = sum(o["coding_status"] == "ok" for o in out)
    print(f"Coded {ok}/{len(out)}; spent in {run_dir.name}: ${client.spent:.2f}. Written to {a.output}")


if __name__ == "__main__":
    main()
