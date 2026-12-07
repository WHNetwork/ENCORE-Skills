import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from encore.adapters import AntigravityAdapter, CodexAdapter, ManualHandoffAdapter, MockAdapter, run_process, validate_result
from encore.core import EncoreError
from encore.storage import redact


def task():
    return {"task_id": "INV-GPT-001", "case_id": "SYNTHETIC-CASE", "agent": "GPT", "platform": "codex",
            "stage": "Investigation", "round": 1, "document_type": "investigation-report"}


class AdapterTests(unittest.TestCase):
    def test_mock_result_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            adapter = MockAdapter("GPT")
            self.assertEqual("COMPLETED", adapter.submit_task(task(), tmp, "synthetic", 1)["status"])
            result = adapter.collect_result(task(), tmp)
            self.assertEqual("SYNTHETIC-MOCK", result["model"])
            self.assertIn("No real research", result["report"])

    def test_12_process_timeout_saves_output_and_stops_process(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_process([sys.executable, "-c", "import time; print('started', flush=True); time.sleep(20)"], "", tmp, .2)
            self.assertEqual("TIMED_OUT", result["status"])
            self.assertIn("started", (Path(tmp) / "stdout.log").read_text(encoding="utf-8"))

    def test_host_commands_have_distinct_confirmed_input_mechanisms(self):
        codex, prompt = CodexAdapter().command_for("codex.exe", Path("workspace"), "中文 task")
        carbon, stream = AntigravityAdapter().command_for("agy.exe", Path("workspace"), "中文 task")
        self.assertIn("exec", codex)
        self.assertEqual("-", codex[-1])
        self.assertEqual("中文 task", prompt)
        self.assertNotIn("--cd", carbon)
        self.assertEqual("中文 task", json.loads(stream)["message"]["content"])
        self.assertNotIn("--dangerously-skip-permissions", carbon)

    def test_real_execution_needs_confirmation(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch("encore.adapters.run_process") as run:
                result = CodexAdapter().submit_task(task(), tmp, "synthetic", 1, execute=False)
            run.assert_not_called()
            self.assertEqual("WAITING_MANUAL", result["status"])

    def test_manual_availability_is_not_invented(self):
        self.assertFalse(ManualHandoffAdapter("Carbon").detect()["available"])
        self.assertTrue(ManualHandoffAdapter("Carbon", {"human": "tester", "statement": "synthetic active session"}).detect()["available"])

    def test_15_result_cannot_swap_identity_but_model_can_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            adapter = MockAdapter("GPT", model="different-model")
            adapter.submit_task(task(), tmp, "synthetic", 1)
            result = adapter.collect_result(task(), tmp)
            self.assertEqual("different-model", result["model"])
            result["agent"] = "Carbon"
            with self.assertRaises(EncoreError):
                validate_result(task(), result, tmp)

    def test_artifacts_cannot_escape_declared_result_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            adapter = MockAdapter("GPT")
            adapter.submit_task(task(), tmp, "synthetic", 1)
            result = adapter.collect_result(task(), tmp)
            result["artifacts"] = [{"path": "../outside.txt", "kind": "data"}]
            with self.assertRaises(EncoreError):
                validate_result(task(), result, tmp)

    def test_logs_scrub_environment_credentials(self):
        with patch.dict(os.environ, {"ENCORE_TEST_API_KEY": "very-secret-synthetic-key"}):
            text = redact("api_key=very-secret-synthetic-key Authorization: Bearer abcdefghijklmnopqrstuvwxyz")
        self.assertNotIn("very-secret-synthetic-key", text)
        self.assertNotIn("abcdefghijklmnopqrstuvwxyz", text)


if __name__ == "__main__":
    unittest.main()
