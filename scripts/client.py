"""OpenRouter client: caches every call, caps spending, and keeps the full record.

Retries cover technical failures only (no usable reply). A model's reply is never
retried, whatever it says, so refusals and truncated answers stay in the data.
"""
import hashlib
import json
import os
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API = "https://openrouter.ai/api/v1"
TRANSIENT_STATUSES = {408, 429, 500, 502, 503, 504}
UNBILLED_STATUSES = {400, 401, 402, 403, 429}
# Some models bill reasoning beyond max_tokens, so a call can modestly exceed its reservation.
# Actual cost always counts toward the budget; only a much larger gap suggests a pricing problem.
OVERRUN_STOP_FACTOR = 5


class StopRun(RuntimeError):
    """Nothing further can succeed: budget reached, bad key, or out of credit."""


class CallFailed(RuntimeError):
    """This call failed; other calls can continue. Rerunning tries it again."""


class TransportError(Exception):
    def __init__(self, message, status=None, retry_after=None):
        super().__init__(message)
        self.status = status
        self.retry_after = retry_after


def load_env(path=".env"):
    """Read KEY=value lines into the environment. The .env file takes precedence."""
    path = Path(path)
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            name, value = line.split("=", 1)
            os.environ[name.strip()] = value.strip().strip("'\"")


def api_key():
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise StopRun("OPENROUTER_API_KEY is not set; add it to .env")
    return key


def get_json(path, key=None):
    headers = {"Authorization": "Bearer " + key} if key else {}
    request = urllib.request.Request(API + path, headers=headers)
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def post_chat(body):
    """Send one chat completion. Raises TransportError if no response arrives."""
    request = urllib.request.Request(
        API + "/chat/completions",
        data=json.dumps(body, ensure_ascii=False).encode(),
        headers={"Authorization": "Bearer " + api_key(), "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            return json.load(response)
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:2000]
        raise TransportError(f"HTTP {e.code}: {detail}", e.code, e.headers.get("Retry-After")) from e
    except (OSError, ValueError) as e:  # dropped connections, timeouts, SSL errors, bad JSON
        raise TransportError(f"{type(e).__name__}: {e}") from e


def write_json(path, data):
    temp = path.with_name(f"{path.name}.{threading.get_ident()}.tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=1))
    os.replace(temp, path)


def per_token_prices(model, catalog, ceiling):
    """Highest per-token prices (prompt, completion) this run will accept for a model."""
    pricing = catalog[model]["pricing"]
    return float(pricing["prompt"]) * ceiling, float(pricing["completion"]) * ceiling


class Client:
    def __init__(self, run_dir, catalog, budget_usd, *, price_ceiling=1.5, retries=3,
                 backoff_seconds=2.0, transport=post_chat):
        self.calls = Path(run_dir) / "calls"
        self.attempts = Path(run_dir) / "attempts"  # failed tries, kept so their cost still counts
        self.calls.mkdir(parents=True, exist_ok=True)
        self.attempts.mkdir(parents=True, exist_ok=True)
        self.catalog = catalog
        self.budget_usd = budget_usd
        self.price_ceiling = price_ceiling
        self.retries = retries
        self.backoff_seconds = backoff_seconds
        self.transport = transport
        self.lock = threading.Lock()
        self.spent = sum(
            json.loads(p.read_text()).get("accounted_usd", 0)
            for folder in (self.calls, self.attempts) for p in folder.glob("*.json")
        )

    def build_body(self, model, messages, *, max_tokens, temperature=None, options=None):
        prompt_price, completion_price = per_token_prices(model, self.catalog, self.price_ceiling)
        body = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "provider": {
                "require_parameters": True,
                "max_price": {"prompt": prompt_price * 1e6, "completion": completion_price * 1e6},
            },
        }
        # Some models reject temperature. The request saved with each call shows what was sent.
        if temperature is not None and "temperature" in self.catalog[model].get("supported_parameters", []):
            body["temperature"] = temperature
        body.update(options or {})
        return body

    def worst_case_usd(self, body):
        """Upper bound on one call's cost. A token is at least one byte, so bytes bound tokens."""
        prompt_price, completion_price = per_token_prices(body["model"], self.catalog, self.price_ceiling)
        request_bytes = len(json.dumps(body["messages"], ensure_ascii=False).encode())
        return (request_bytes + 200) * prompt_price + body["max_tokens"] * completion_price

    def _reserve(self, amount):
        with self.lock:
            if self.spent + amount > self.budget_usd:
                raise StopRun(
                    f"Budget cap: ${self.spent:.4f} used or reserved, next call could cost "
                    f"${amount:.4f}, cap is ${self.budget_usd:.2f}"
                )
            self.spent += amount

    def _settle(self, reserved, actual):
        with self.lock:
            self.spent += actual - reserved

    def _archive(self, path, call_id):
        os.replace(path, self.attempts / f"{call_id}-{time.time_ns()}.json")

    def call(self, label, body):
        """Return the saved record for this request, calling the API only if there isn't one."""
        call_id = hashlib.sha256(
            json.dumps({"label": label, "request": body}, sort_keys=True, ensure_ascii=False).encode()
        ).hexdigest()[:24]
        path = self.calls / f"{call_id}.json"
        if path.exists():
            record = json.loads(path.read_text())
            if record["status"] == "ok":
                return record
            self._archive(path, call_id)  # left pending by a crash; its reservation stays counted

        reserved = self.worst_case_usd(body)
        for attempt in range(self.retries + 1):
            self._reserve(reserved)
            record = {
                "id": call_id, "label": label, "attempt": attempt, "started_at": _now(),
                "status": "pending", "accounted_usd": reserved, "cost_basis": "reserved",
                "request": body,
            }
            write_json(path, record)
            delay = self.backoff_seconds * 2 ** attempt
            try:
                response = self.transport(body)
            except TransportError as e:
                record["error"] = str(e)
                record["http_status"] = e.status
                if e.status in UNBILLED_STATUSES:  # rejected before the model ran
                    record["accounted_usd"], record["cost_basis"] = 0.0, "unbilled"
                retryable = e.status is None or e.status in TRANSIENT_STATUSES
                fatal = e.status in (401, 402, 403)
                if e.retry_after:
                    try:
                        delay = min(60.0, max(delay, float(e.retry_after)))
                    except ValueError:
                        pass
            else:
                record["response"] = response
                record["completed_at"] = _now()
                cost = (response.get("usage") or {}).get("cost")
                if isinstance(cost, (int, float)) and cost >= 0:
                    record["accounted_usd"], record["cost_basis"] = float(cost), "reported"
                problem = _technical_problem(response)
                over_budget = record["accounted_usd"] > reserved * OVERRUN_STOP_FACTOR
                if problem is None:
                    record["status"] = "ok"
                    write_json(path, record)
                    self._settle(reserved, record["accounted_usd"])
                    if over_budget:
                        raise StopRun(f"Call {call_id} cost over {OVERRUN_STOP_FACTOR}x its reserved maximum")
                    return record
                record["error"] = problem
                retryable, fatal = True, over_budget

            record["status"] = "failed"
            write_json(path, record)
            self._archive(path, call_id)
            self._settle(reserved, record["accounted_usd"])
            if fatal:
                raise StopRun(record.get("error", "Stopping run"))
            if not retryable or attempt == self.retries:
                raise CallFailed(f"{label}: {record['error']}")
            time.sleep(delay)


def _technical_problem(response):
    """Why a response contains no model reply, or None if it has one."""
    if isinstance(response.get("error"), dict):
        return f"Provider error: {response['error']}"
    choices = response.get("choices") or []
    if not choices:
        return "Response had no choices"
    if isinstance(choices[0].get("error"), dict):
        return f"Provider error: {choices[0]['error']}"
    return None


def _now():
    return datetime.now(timezone.utc).isoformat()
