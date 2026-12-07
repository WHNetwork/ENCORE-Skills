from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from encore.adapters import CodexAdapter, MockAdapter
from encore.core import EncoreError
from encore.orchestrator import Orchestrator

HUMAN = ("HumanTester", "Synthetic human instruction")


class StateRetryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.adapters = {a: MockAdapter(a) for a in ("Carbon", "GPT")}
        self.app = Orchestrator(Path(self.tmp.name) / "projects", self.adapters)
        self.identity = "SYNTHETIC-RETRY"
        self.app.create({"question": "Synthetic", "goal": "Test retry"}, *HUMAN, self.identity, mock=True)

    def tearDown(self):
        self.tmp.cleanup()

    def test_saved_running_task_requires_human_confirmation_then_explicit_retry(self):
        self.adapters["GPT"].failure = "FAILED"
        self.app.research(self.identity)
        with self.app.store.lock(self.identity) as directory:
            p = self.app.store.load(directory)
            p["tasks"]["B0001-GPT"]["status"] = "RUNNING"
            self.app._save(directory, p, "SYNTHETIC_PARENT_INTERRUPTION")
        with self.assertRaises(EncoreError):
            self.app.resume(self.identity, *HUMAN)
        p = self.app.resume(self.identity, *HUMAN, confirm_stopped=["B0001-GPT"])
        self.assertEqual("INTERRUPTED", p["tasks"]["B0001-GPT"]["status"])
        self.adapters["GPT"].failure = None
        self.app.run(self.identity)
        self.assertEqual(1, len(self.adapters["GPT"].calls))
        self.app.run(self.identity, retry=True)
        self.assertEqual(1, len(self.adapters["Carbon"].calls))
        self.assertEqual(2, len(self.adapters["GPT"].calls))

    def test_events_are_audit_only_and_corrupt_state_is_not_reconstructed(self):
        p = self.app.research(self.identity)
        directory = self.app.store.directory(self.identity)
        with (directory / "events.jsonl").open("a", encoding="utf-8") as stream:
            stream.write('{"type":"SYNTHETIC_INCOMPLETE')
        self.assertEqual(p["reports"], self.app.status(self.identity)["reports"])
        self.assertTrue(self.app.store.events(directory))
        self.app.pause(self.identity, *HUMAN)
        self.assertEqual("PROJECT_PAUSED", self.app.store.events(directory)[-1]["type"])
        (directory / "project.json").write_text('{"state":', encoding="utf-8")
        with self.assertRaises(ValueError):
            self.app.status(self.identity)

    def test_report_commit_keeps_submitted_task_and_report_together(self):
        original = self.app._save
        def crash_after_commit(directory, project, event, details=None):
            original(directory, project, event, details)
            if event == "REPORT_SUBMITTED":
                raise OSError("Synthetic log error after authoritative commit")
        with patch.object(self.app, "_save", side_effect=crash_after_commit):
            with self.assertRaises(OSError):
                self.app.research(self.identity)
        p = self.app.run(self.identity)
        self.assertEqual(2, len(p["reports"]))
        self.assertEqual(1, len(self.adapters["Carbon"].calls))
        self.assertEqual(1, len(self.adapters["GPT"].calls))

    def test_native_launch_failure_pauses_at_saved_stage(self):
        class BrokenNative(CodexAdapter):
            def detect(self):
                return {"available": True, "programmatic": True}
            def submit_task(self, *args, **kwargs):
                raise OSError("Synthetic launch failure")
        self.adapters["GPT"] = BrokenNative()
        p = self.app.research(self.identity)
        self.assertEqual("PAUSED", p["state"])
        self.assertEqual("INDEPENDENT_RESEARCH", p["pause"]["state"])
        self.assertEqual(1, len(p["reports"]))
        self.assertEqual("FAILED", p["tasks"]["B0001-GPT"]["status"])

    def test_human_pause_and_resume_preserve_source(self):
        p = self.app.pause(self.identity, *HUMAN)
        self.assertEqual("PAUSED", p["state"])
        self.assertEqual("human", p["pause"]["source"])
        self.assertEqual("CREATED", self.app.resume(self.identity, *HUMAN)["state"])

    def test_adapter_cannot_impersonate_other_role(self):
        self.adapters["GPT"] = MockAdapter("Carbon")
        with self.assertRaises(EncoreError):
            self.app.research(self.identity)

    def test_simple_lock_prevents_concurrent_project_mutation(self):
        with self.app.store.lock(self.identity):
            with self.assertRaises(EncoreError):
                self.app.status(self.identity)

    def test_old_data_is_not_migrated_or_modified(self):
        directory = self.app.store.directory(self.identity)
        path = directory / "project.json"
        path.write_text('{"encore_version":"0.4.0","state":"historical"}', encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises(EncoreError):
            self.app.status(self.identity)
        self.assertEqual(before, path.read_bytes())
