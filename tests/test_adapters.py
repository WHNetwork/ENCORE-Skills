import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from encore.adapters import AntigravityAdapter, CodexAdapter, MockAdapter, run_process, validate_result
from encore.core import EncoreError
from encore.storage import redact


def task(agent="GPT"):
    return {"task_id": "B0001-" + agent, "project_id": "SYNTHETIC-PROJECT", "agent": agent,
            "platform": "codex" if agent == "GPT" else "antigravity",
            "stage": "Independent Research", "round": 1, "document_type": "independent-research-report"}


class AdapterTests(unittest.TestCase):
    def test_mock_result_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            adapter = MockAdapter("GPT")
            self.assertEqual("COMPLETED", adapter.submit_task(task(), tmp, "synthetic", 1)["status"])
            self.assertIn("No real research", adapter.collect_result(task(), tmp)["report"])

    def test_timeout_stops_local_process_and_retains_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_process([sys.executable, "-c", "import time; print('started', flush=True); time.sleep(20)"], "", tmp, .5)
            self.assertEqual("TIMED_OUT", result["status"])
            self.assertIn("started", (Path(tmp) / "stdout.log").read_text(encoding="utf-8"))

    def test_confirmed_host_commands(self):
        workspace = Path("workspace 中文").resolve()
        codex, stdin = CodexAdapter().command_for("codex.exe", workspace, "中文 task")
        carbon, empty = AntigravityAdapter().command_for("agy.exe", workspace, "中文 task")
        self.assertEqual(["agy.exe", "-p", "中文 task", "--output-format", "json",
                          "--json-schema", "result-schema.json", "--sandbox"], carbon)
        self.assertEqual("", empty)
        self.assertEqual("-", codex[-1])
        self.assertEqual("中文 task", stdin)
        self.assertEqual(str(workspace), codex[codex.index("--cd") + 1])
        for flag in ("--output-schema", "--output-last-message", "--ephemeral", "--json", "--sandbox"):
            self.assertIn(flag, codex)

    def test_native_execution_without_execute_creates_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            for adapter in (CodexAdapter(), AntigravityAdapter()):
                with patch("encore.adapters.run_process") as run:
                    result = adapter.submit_task(task(adapter.agent), tmp, "synthetic", 1)
                run.assert_not_called()
                self.assertEqual("EXECUTION_REQUIRED", result["status"])
            self.assertEqual([], list(Path(tmp).iterdir()))

    def test_antigravity_success_envelope_and_formal_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp) / "fixture"
            fixture.mkdir()
            mock = MockAdapter("Carbon")
            mock.submit_task(task("Carbon"), fixture, "", 1)
            result = mock.collect_result(task("Carbon"), fixture)
            AntigravityAdapter().extract_result(tmp, json.dumps({"status": "SUCCESS", "response": json.dumps(result)}))
            self.assertEqual(result, AntigravityAdapter().collect_result(task("Carbon"), tmp))

    def test_antigravity_rejects_error_invalid_and_unstructured_responses(self):
        with tempfile.TemporaryDirectory() as tmp:
            for envelope in ("garbage", "[]", '{"status":"AUTH_ERROR","response":"{}"}',
                             '{"status":"SUCCESS","response":"not json"}', '{"status":"SUCCESS","response":"[]"}'):
                with self.subTest(envelope=envelope), self.assertRaises(EncoreError):
                    AntigravityAdapter().extract_result(tmp, envelope)
            self.assertFalse((Path(tmp) / "result.json").exists())

    def test_codex_reads_structured_last_message_not_stdout(self):
        with tempfile.TemporaryDirectory() as tmp:
            adapter = CodexAdapter()
            with self.assertRaises(EncoreError):
                adapter.extract_result(tmp, '{"type":"result"}')
            MockAdapter("GPT").submit_task(task(), tmp, "", 1)
            adapter.extract_result(tmp, "synthetic event stream")
            self.assertEqual("GPT", adapter.collect_result(task(), tmp)["agent"])

    def test_process_launch_uses_workspace_stdin_and_opt_in(self):
        with tempfile.TemporaryDirectory() as tmp:
            adapter = AntigravityAdapter()
            with patch.object(adapter, "detect", return_value={"programmatic": True, "executable": "synthetic.exe"}), \
                    patch("encore.adapters.run_process", return_value={"status": "FAILED", "stdout": "", "stderr": "synthetic authentication failure", "returncode": 1}) as run:
                result = adapter.submit_task(task("Carbon"), tmp, "prompt", 17, execute=True)
            self.assertEqual("FAILED", result["status"])
            self.assertEqual(("", tmp, 17), run.call_args.args[1:4])

    def test_role_binding_and_output_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            adapter = MockAdapter("GPT", model="changed-model")
            adapter.submit_task(task(), tmp, "", 1)
            result = adapter.collect_result(task(), tmp)
            self.assertEqual("changed-model", result["model"])
            result["agent"] = "Carbon"
            with self.assertRaises(EncoreError):
                validate_result(task(), result, tmp)
            result["agent"] = "GPT"
            result["artifacts"] = [{"path": "../outside.txt", "kind": "data"}]
            with self.assertRaises(EncoreError):
                validate_result(task(), result, tmp)

    def test_detect_needs_successful_version_and_local_help(self):
        from subprocess import CompletedProcess
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "fake.exe"
            exe.touch()
            adapter = AntigravityAdapter(str(exe))
            good = CompletedProcess([], 0, " ".join(adapter.required_flags), "")
            bad = CompletedProcess([], 1, "", "synthetic error")
            with patch("encore.adapters.subprocess.run", side_effect=[good, good]):
                self.assertTrue(adapter.detect()["programmatic"])
            with patch("encore.adapters.subprocess.run", side_effect=[bad, good]):
                self.assertFalse(adapter.detect()["programmatic"])
            self.assertFalse(CodexAdapter(str(exe.parent / "missing.exe")).detect()["available"])

    def test_logs_scrub_credentials(self):
        with patch.dict(os.environ, {"ENCORE_TEST_API_KEY": "very-secret-synthetic-key"}):
            text = redact("api_key=very-secret-synthetic-key Authorization: Bearer abcdefghijklmnopqrstuvwxyz")
        self.assertNotIn("very-secret-synthetic-key", text)
        self.assertNotIn("abcdefghijklmnopqrstuvwxyz", text)
