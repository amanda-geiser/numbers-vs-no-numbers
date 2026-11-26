#!/usr/bin/env python3
"""Run every stimulus on every model.

  python3 scripts/run.py --config configs/main.json --check            test the key and model IDs (free)
  python3 scripts/run.py --config configs/main.json                    show the trial count and maximum cost (free)
  python3 scripts/run.py --config configs/main.json --live --limit 2   try 2 stimuli per model
  python3 scripts/run.py --config configs/main.json --live             run everything; finished calls are reused

Each stimulus file holds both option orders, so "repeats" is per order (10 -> 20 responses per scenario
per condition). Results go to runs/<experiment>/results.csv. budget_usd is a hard spending cap.
"""
import argparse
import csv
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from client import CallFailed, Client, StopRun, api_key, get_json, load_env

ROOT = Path(__file__).resolve().parents[1]
RESERVED_FIELDS = {"id", "condition", "system", "prompt", "messages"}


def load_stimuli(path):
    stimuli, seen = [], set()
    for number, line in enumerate(Path(path).read_text().splitlines(), 1):
        if not line.strip():
            continue
        where = f"{path}, line {number}"
        try:
            stimulus = json.loads(line)
        except json.JSONDecodeError as e:
            raise SystemExit(f"{where}: invalid JSON ({e})")
        if "id" not in stimulus:
            raise SystemExit(f"{where}: missing id")
        if stimulus["id"] in seen:
            raise SystemExit(f"{where}: duplicate id {stimulus['id']!r}")
        if ("prompt" in stimulus) == ("messages" in stimulus):
            raise SystemExit(f"{where}: needs exactly one of prompt or messages")
        if "messages" in stimulus and "system" in stimulus:
            raise SystemExit(f"{where}: put the system prompt inside messages")
        seen.add(stimulus["id"])
        stimuli.append(stimulus)
    if not stimuli:
        raise SystemExit(f"{path}: no stimuli found")
    return stimuli


def to_messages(stimulus):
    if "messages" in stimulus:
        return stimulus["messages"]
    system = [{"role": "system", "content": stimulus["system"]}] if stimulus.get("system") else []
    return system + [{"role": "user", "content": stimulus["prompt"]}]


def fetch_catalog(run_dir):
    """Fetch model data and keep a copy with the run as a record of the prices used."""
    catalog = {m["id"]: m for m in get_json("/models")["data"]}
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "catalog.json").write_text(json.dumps(catalog))
    return catalog


def check_models(models, catalog):
    if not models:
        raise SystemExit('No models chosen: add OpenRouter model IDs to "models" in the config file')
    unknown = [m for m in models if m not in catalog]
    if unknown:
        raise SystemExit(f"Not on OpenRouter: {', '.join(unknown)}")


def build_trials(config, stimuli, client):
    trials = []
    for model in config["models"]:
        for stimulus in stimuli:
            for repeat in range(config["repeats"]):
                body = client.build_body(
                    model, to_messages(stimulus), max_tokens=config["max_tokens"],
                    temperature=config.get("temperature"),
                    options=config.get("model_options", {}).get(model),
                )
                label = f"{stimulus['id']}/repeat{repeat}"
                trials.append({"stimulus": stimulus, "model": model, "repeat": repeat, "label": label, "body": body})
    return trials


def write_results(path, rows, stimuli):
    extra = sorted({k for s in stimuli for k in s} - RESERVED_FIELDS)
    fields = ["stimulus_id", "condition", *extra, "model", "repeat", "status", "response", "reasoning",
              "finish_reason", "served_by_model", "provider", "prompt_tokens", "completion_tokens",
              "reasoning_tokens", "cost_usd", "call_id", "error"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fields)
        writer.writeheader()
        writer.writerows(rows)


def reasoning_text(message):
    """The chain of thought returned with a reply, or "" if the provider returned none."""
    if message.get("reasoning"):
        return message["reasoning"]
    parts = [d.get("text") or d.get("summary") or "" for d in message.get("reasoning_details") or []]
    return "\n".join(p for p in parts if p)


def result_row(trial, record, error):
    stimulus = trial["stimulus"]
    row = {
        "stimulus_id": stimulus["id"], "condition": stimulus.get("condition", ""),
        "model": trial["model"], "repeat": trial["repeat"],
        **{k: v for k, v in stimulus.items() if k not in RESERVED_FIELDS},
    }
    if record is None:
        row.update(status="failed" if error else "not_run", error=error or "")
        return row
    response = record["response"]
    choice = response["choices"][0]
    message = choice.get("message", {})
    usage = response.get("usage") or {}
    row.update(
        status="ok", response=message.get("content") or "", reasoning=reasoning_text(message),
        finish_reason=choice.get("finish_reason", ""), served_by_model=response.get("model", ""),
        provider=response.get("provider", ""), prompt_tokens=usage.get("prompt_tokens", ""),
        completion_tokens=usage.get("completion_tokens", ""),
        reasoning_tokens=(usage.get("completion_tokens_details") or {}).get("reasoning_tokens", ""),
        cost_usd=record["accounted_usd"], call_id=record["id"],
    )
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", default=str(ROOT / "configs" / "main.json"))
    parser.add_argument("--check", action="store_true", help="test the key and model IDs; no model is run")
    parser.add_argument("--live", action="store_true", help="make paid API calls")
    parser.add_argument("--limit", type=int, help="use only the first N stimuli")
    args = parser.parse_args()

    load_env(ROOT / ".env")
    config = json.loads(Path(args.config).read_text())
    run_dir = ROOT / "runs" / config["experiment"]
    catalog = fetch_catalog(run_dir)

    if args.check:
        data = get_json("/key", api_key())["data"]
        print(f"Key OK. Usage so far: ${data.get('usage', 0):.4f}. Key limit: {data.get('limit')}.")
        if config["models"]:
            check_models(config["models"], catalog)
            print("Models OK:", ", ".join(config["models"]))
        else:
            print('No models chosen yet: add them to "models" in the config file.')
        return

    check_models(config["models"], catalog)
    stimuli = load_stimuli(ROOT / config["stimuli"])[: args.limit]
    client = Client(run_dir, catalog, config["budget_usd"],
                    price_ceiling=config.get("price_ceiling", 1.5), retries=config.get("retries", 3))
    trials = build_trials(config, stimuli, client)
    maximum = sum(client.worst_case_usd(t["body"]) for t in trials)
    print(f"{len(config['models'])} models x {len(stimuli)} stimuli x {config['repeats']} repeats = {len(trials)} trials")
    print(f"Maximum cost if nothing is cached: ${maximum:.2f}. Already spent: ${client.spent:.4f}. Cap: ${config['budget_usd']:.2f}.")
    if not args.live:
        print("No API calls made. Add --live to run.")
        return

    outcomes, stop = {}, None
    with ThreadPoolExecutor(config.get("concurrency", 4)) as pool:
        futures = {pool.submit(client.call, t["label"], t["body"]): i for i, t in enumerate(trials)}
        for done, future in enumerate(as_completed(futures), 1):
            index = futures[future]
            if future.cancelled():  # cancelled after a stop; reported as not_run
                continue
            try:
                outcomes[index] = (future.result(), None)
            except StopRun as e:
                stop = stop or str(e)
                for waiting in futures:
                    waiting.cancel()
            except CallFailed as e:
                outcomes[index] = (None, str(e))
            if done % 25 == 0:
                print(f"  {done}/{len(trials)} finished; ${client.spent:.4f} used or reserved")

    rows = [result_row(t, *outcomes.get(i, (None, None))) for i, t in enumerate(trials)]
    results = run_dir / "results.csv"
    write_results(results, rows, stimuli)
    counts = {status: sum(r["status"] == status for r in rows) for status in ("ok", "failed", "not_run")}
    flagged = sum(r["status"] == "ok" and (r["finish_reason"] != "stop" or not r["response"]) for r in rows)
    print(f"Done: {counts['ok']} ok, {counts['failed']} failed, {counts['not_run']} not run. Total spent: ${client.spent:.4f}.")
    print(f"{flagged} replies were empty or did not end normally: check finish_reason.")
    print(f"Results: {results}")
    if stop:
        sys.exit(f"Stopped early: {stop}")


if __name__ == "__main__":
    main()
