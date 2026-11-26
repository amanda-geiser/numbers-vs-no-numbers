import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
"""Offline tests: a fake transport stands in for the API, so nothing is sent or spent."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from client import CallFailed, Client, StopRun, TransportError
from run import load_stimuli, reasoning_text, to_messages

CATALOG = {"lab/model": {"pricing": {"prompt": "0.000001", "completion": "0.000002"},
                         "supported_parameters": ["temperature"]},
           "lab/no-temp": {"pricing": {"prompt": "0.000001", "completion": "0.000002"},
                           "supported_parameters": []}}


def reply(text="hello", cost=0.0001, finish="stop"):
    return {"model": "lab/model", "provider": "P", "usage": {"cost": cost},
            "choices": [{"finish_reason": finish, "message": {"content": text}}]}


class Fake:
    """Plays back a list of replies and exceptions, counting the calls it receives."""
    def __init__(self, *script):
        self.script, self.calls = list(script), 0

    def __call__(self, body):
        self.calls += 1
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


class ClientTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.run_dir = folder.name

    def client(self, fake, budget=10.0):
        return Client(self.run_dir, CATALOG, budget, backoff_seconds=0, transport=fake, retries=2)

    def body(self, client, **kwargs):
        return client.build_body("lab/model", [{"role": "user", "content": "hi"}], max_tokens=100, **kwargs)

    def test_finished_call_is_reused_and_not_paid_for_twice(self):
        fake = Fake(reply())
        client = self.client(fake)
        client.call("a", self.body(client))
        self.assertEqual(client.call("a", self.body(client))["status"], "ok")
        again = self.client(fake)  # as after a restart
        self.assertEqual(again.call("a", self.body(again))["status"], "ok")
        self.assertEqual(fake.calls, 1)
        self.assertAlmostEqual(again.spent, 0.0001)

    def test_repeats_are_separate_calls(self):
        fake = Fake(reply(), reply())
        client = self.client(fake)
        client.call("a/repeat0", self.body(client))
        client.call("a/repeat1", self.body(client))
        self.assertEqual(fake.calls, 2)

    def test_technical_failures_are_retried_and_their_cost_stays_counted(self):
        fake = Fake(TransportError("HTTP 503", 503), TransportError("dropped"), reply())
        client = self.client(fake)
        body = self.body(client)
        record = client.call("a", body)
        self.assertEqual((record["status"], fake.calls), ("ok", 3))
        self.assertAlmostEqual(client.spent, 2 * client.worst_case_usd(body) + 0.0001)

    def test_model_replies_are_never_retried(self):
        for text, finish in (("I can't help with that.", "stop"), ("cut off", "length"), ("", "content_filter")):
            fake = Fake(reply(text, finish=finish))
            client = self.client(fake)
            record = client.call(text + finish, self.body(client))
            self.assertEqual((record["status"], fake.calls), ("ok", 1))

    def test_provider_error_inside_a_200_counts_as_technical(self):
        fake = Fake({"error": {"code": 502, "message": "upstream"}}, reply())
        client = self.client(fake)
        self.assertEqual(client.call("a", self.body(client))["status"], "ok")
        self.assertEqual(fake.calls, 2)

    def test_retries_run_out_and_a_rerun_tries_again(self):
        fake = Fake(*[TransportError("HTTP 503", 503)] * 3, reply())
        client = self.client(fake)
        with self.assertRaises(CallFailed):
            client.call("a", self.body(client))
        self.assertEqual(client.call("a", self.body(client))["status"], "ok")

    def test_bad_request_is_not_retried(self):
        fake = Fake(TransportError("HTTP 400", 400))
        client = self.client(fake)
        with self.assertRaises(CallFailed):
            client.call("a", self.body(client))
        self.assertEqual(fake.calls, 1)
        self.assertEqual(client.spent, 0)  # rejected before the model ran, so not billed

    def test_bad_key_and_empty_credit_stop_the_run_without_cost(self):
        for status in (401, 402):
            fake = Fake(TransportError(f"HTTP {status}", status))
            client = self.client(fake)
            start = client.spent
            with self.assertRaises(StopRun):
                client.call(f"s{status}", self.body(client))
            self.assertAlmostEqual(client.spent, start)
            self.assertEqual(fake.calls, 1)

    def test_budget_cap_blocks_the_call_before_sending(self):
        fake = Fake(reply())
        client = self.client(fake, budget=0.0001)
        with self.assertRaises(StopRun):
            client.call("a", self.body(client))
        self.assertEqual(fake.calls, 0)

    def test_cost_above_the_reserved_maximum_is_kept_and_stops_the_run(self):
        fake = Fake(reply(cost=5.0))
        client = self.client(fake)
        with self.assertRaises(StopRun):
            client.call("a", self.body(client))
        self.assertAlmostEqual(client.spent, 5.0)
        self.assertAlmostEqual(self.client(Fake()).spent, 5.0)  # still counted after a restart

    def test_modest_overrun_continues_and_full_cost_is_counted(self):
        fake = Fake(reply())
        client = self.client(fake)
        body = self.body(client)
        cost = client.worst_case_usd(body) * 2
        fake.script = [reply(cost=cost)]
        self.assertEqual(client.call("a", body)["status"], "ok")
        self.assertAlmostEqual(client.spent, cost)

    def test_budget_still_blocks_new_calls_after_an_overrun(self):
        fake = Fake(reply())
        client = self.client(fake, budget=0.001)
        body = self.body(client)
        fake.script = [reply(cost=client.worst_case_usd(body) * 2)]
        client.call("a", body)
        with self.assertRaises(StopRun):
            client.call("b", body)
        self.assertEqual(fake.calls, 1)

    def test_crashed_call_stays_counted_after_restart(self):
        client = self.client(Fake())
        body = self.body(client)
        reservation = client.worst_case_usd(body)

        def crash(_):
            raise KeyboardInterrupt
        client.transport = crash
        with self.assertRaises(KeyboardInterrupt):
            client.call("a", body)
        fake = Fake(reply())
        restarted = self.client(fake)
        self.assertAlmostEqual(restarted.spent, reservation)
        restarted.call("a", body)
        self.assertAlmostEqual(restarted.spent, reservation + 0.0001)

    def test_temperature_is_only_sent_to_models_that_support_it(self):
        client = self.client(Fake())
        self.assertEqual(self.body(client, temperature=1.0)["temperature"], 1.0)
        no_temp = client.build_body("lab/no-temp", [], max_tokens=10, temperature=1.0)
        self.assertNotIn("temperature", no_temp)


class ReasoningTests(unittest.TestCase):
    def test_reasoning_is_read_from_either_response_field(self):
        self.assertEqual(reasoning_text({"reasoning": "thinking"}), "thinking")
        details = [{"type": "reasoning.text", "text": "a"}, {"type": "reasoning.summary", "summary": "b"},
                   {"type": "reasoning.encrypted", "data": "hidden"}]
        self.assertEqual(reasoning_text({"reasoning_details": details}), "a\nb")
        self.assertEqual(reasoning_text({"content": "answer"}), "")


class StimuliTests(unittest.TestCase):
    def write(self, text):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "s.jsonl"
        path.write_text(text)
        return path

    def test_system_and_prompt_become_messages(self):
        stimulus = load_stimuli(self.write(json.dumps({"id": "a", "system": "S", "prompt": "P"})))[0]
        self.assertEqual(to_messages(stimulus), [{"role": "system", "content": "S"}, {"role": "user", "content": "P"}])

    def test_bad_stimuli_are_rejected(self):
        for text in ('{"id": "a", "prompt": "x"}\n{"id": "a", "prompt": "y"}', '{"prompt": "x"}', '{"id": "a"}',
                     '{"id": "a", "prompt": "x", "messages": []}', "not json", ""):
            with self.assertRaises(SystemExit):
                load_stimuli(self.write(text))


if __name__ == "__main__":
    unittest.main()
