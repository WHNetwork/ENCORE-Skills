from pathlib import Path
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from encore.adapters import CodexAdapter, ManualHandoffAdapter, MockAdapter
from encore.core import EncoreError
from encore.orchestrator import Orchestrator


class RecoveryHandoffTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="encore hybrid ")
        self.root = Path(self.temp.name)
        self.adapters = {a: ManualHandoffAdapter(a, {"reference": "synthetic-human-availability"}) for a in ("Carbon", "GPT")}
        self.app = Orchestrator(self.root / "cases", self.adapters)
        self.identity = "SYNTHETIC-HYBRID"
        self.app.create({"question": "Synthetic handoff", "goal": "Test manual protocol"}, "HumanTester", "Create synthetic handoff fixture", self.identity)

    def tearDown(self):
        self.temp.cleanup()

    def result_for(self, task):
        directory = self.root / ("return-" + task["task_id"])
        directory.mkdir()
        # A synthetic fixture stands in for the externally supplied package.
        # This is never reported as an actual Antigravity/Codex model run.
        MockAdapter(task["agent"]).submit_task(task, directory, "synthetic", 1)
        return directory / "result.json"

    def test_hybrid_collects_two_actual_handoff_envelopes_before_advancing(self):
        case = self.app.investigate(self.identity)
        self.assertEqual("HYBRID", case["execution_mode"])
        self.assertTrue(all(t["status"] == "WAITING_MANUAL" for t in case["tasks"].values()))
        tasks = list(case["tasks"].values())
        first = self.app.submit(self.identity, tasks[0]["task_id"], self.result_for(tasks[0]), "HumanTester", "Import synthetic fixture, not real model output")
        self.assertEqual("INVESTIGATION_IN_PROGRESS", first["state"])
        second = self.app.submit(self.identity, tasks[1]["task_id"], self.result_for(tasks[1]), "HumanTester", "Import other synthetic fixture")
        self.assertEqual("INVESTIGATION_COMPLETED", second["state"])
        self.assertEqual({"HUMAN_ATTESTED_HANDOFF"}, {r["execution_source"] for r in second["reports"]})

    def test_manual_joint_waits_for_first_contribution_before_second_package(self):
        case = self.app.joint(self.identity, "HumanTester", "Synthetic direct collaboration", "DIRECT_JOINT")
        carbon, gpt = list(case["tasks"].values())
        self.assertEqual("WAITING_MANUAL", carbon["status"])
        self.assertEqual("PLANNED", gpt["status"])
        self.app.submit(self.identity, carbon["task_id"], self.result_for(carbon), "HumanTester", "Synthetic Carbon contribution")
        case = self.app.run(self.identity)
        gpt = case["tasks"][gpt["task_id"]]
        self.assertTrue(any(row["owner"] == "Carbon" for row in gpt["input_manifest"]))

    def test_recovery_reconciles_formal_submission_without_new_ai_call(self):
        self.adapters.update({a: MockAdapter(a) for a in self.adapters})
        original_finish = self.app._finish

        def crash_after_both(directory, case):
            batch = self.app._batch(case)
            if batch and all(case["tasks"][t]["status"] == "SUBMITTED" for t in batch["tasks"]):
                raise RuntimeError("synthetic parent crash after durable report commit")
            return original_finish(directory, case)

        with patch.object(self.app, "_finish", side_effect=crash_after_both):
            with self.assertRaises(RuntimeError):
                self.app.investigate(self.identity)
        case = self.app.run(self.identity)
        self.assertEqual("INVESTIGATION_COMPLETED", case["state"])
        self.assertEqual(1, len(self.adapters["Carbon"].calls))
        self.assertEqual(1, len(self.adapters["GPT"].calls))

    def test_wrongly_bound_adapter_is_rejected_before_call(self):
        self.adapters["GPT"] = MockAdapter("Carbon")
        with self.assertRaises(EncoreError):
            self.app.investigate(self.identity)
        self.assertEqual([], self.adapters["GPT"].calls)

    def test_manual_parent_crash_requires_confirmation_before_retry(self):
        case = self.app.investigate(self.identity)
        task_id = next(iter(case["tasks"]))
        with self.app.store.lock(self.identity) as directory:
            data = self.app.store.load(directory)
            data["tasks"][task_id]["status"] = "RUNNING"
            self.app._save(directory, data, "SYNTHETIC_RUNNING_PARENT_CRASH")
        with self.assertRaises(EncoreError):
            self.app.resume(self.identity, "HumanTester", "Resume without claiming process stopped")
        case = self.app.resume(self.identity, "HumanTester", "Confirmed synthetic process stopped", [task_id])
        self.assertEqual("INTERRUPTED", case["tasks"][task_id]["status"])

    def test_human_pause_does_not_claim_platform_failure(self):
        paused = self.app.pause(self.identity, "HumanTester", "Pause before initial research")
        self.assertEqual("DEFERRED", paused["state"])
        resumed = self.app.resume(self.identity, "HumanTester", "Continue from original node")
        self.assertEqual("CREATED", resumed["state"])

    def test_changed_staged_input_is_rejected_before_formal_submission(self):
        case = self.app.investigate(self.identity)
        task = next(iter(case["tasks"].values()))
        workspace = self.app.store.directory(self.identity) / task["workspace"]
        path = workspace / task["input_manifest"][0]["path"]
        path.write_text("changed synthetic baseline", encoding="utf-8")
        with self.assertRaises(EncoreError):
            self.app.submit(self.identity, task["task_id"], self.result_for(task), "HumanTester", "Synthetic changed input")
        self.assertEqual([], self.app.status(self.identity)["reports"])

    def test_pending_draft_cannot_be_duplicated_and_can_be_redesignated_after_stop(self):
        self.adapters.update({a: MockAdapter(a) for a in self.adapters})
        self.app.investigate(self.identity)
        self.app.prosecute(self.identity)
        self.app.unseal(self.identity)
        self.adapters["Carbon"] = ManualHandoffAdapter("Carbon", {"reference": "synthetic-session"})
        case = self.app.prepare_trial(self.identity, "HumanTester", "Carbon begins synthetic draft", "Carbon")
        old = case["batches"][-1]["tasks"][0]
        with self.assertRaises(EncoreError):
            self.app.prepare_trial(self.identity, "HumanTester", "Must not duplicate running draft", "GPT")
        self.app.resume(self.identity, "HumanTester", "Old synthetic draft stopped", [old])
        case = self.app.prepare_trial(self.identity, "HumanTester", "GPT now drafts instead", "GPT")
        self.assertEqual("CANCELLED", case["tasks"][old]["status"])
        self.assertEqual("READY_FOR_TRIAL", case["state"])

    def test_native_process_launch_failure_suspends_at_saved_node(self):
        class BrokenNative(CodexAdapter):
            def detect(self):
                return {"available": True, "programmatic": True, "platform": "codex", "agent": "GPT"}

            def submit_task(self, *args, **kwargs):
                raise OSError("synthetic native launch failure; no real CLI was called")

        self.adapters["GPT"] = BrokenNative()
        self.adapters["Carbon"] = MockAdapter("Carbon")
        case = self.app.investigate(self.identity)
        self.assertEqual("SUSPENDED_PLATFORM_UNAVAILABLE", case["state"])
        self.assertEqual("INVESTIGATION_IN_PROGRESS", case["suspension"]["state"])
        self.assertEqual(1, len(case["reports"]))
        self.assertEqual("MOCK", case["reports"][0]["execution_source"])

    def test_dossier_assembly_crash_preserves_old_version_without_redrafting(self):
        self.adapters.update({a: MockAdapter(a) for a in self.adapters})
        self.app.investigate(self.identity)
        self.app.prosecute(self.identity)
        self.app.unseal(self.identity)
        original_save = self.app._save

        def crash_before_batch_commit(directory, case, event, details=None):
            if event == "BATCH_COMPLETED" and self.app._batch(case)["stage"] == "Pre-Trial":
                raise RuntimeError("synthetic crash after derived dossier file creation")
            return original_save(directory, case, event, details)

        with patch.object(self.app, "_save", side_effect=crash_before_batch_commit):
            with self.assertRaises(RuntimeError):
                self.app.prepare_trial(self.identity, "HumanTester", "Draft synthetic dossier", "GPT")
        self.app.resume(self.identity, "HumanTester", "Recover after synthetic parent crash")
        case = self.app.run(self.identity)
        self.assertEqual("READY_FOR_TRIAL", case["state"])
        self.assertTrue(case["dossier"].endswith(".v2.md"))
        self.assertEqual(1, sum(t["stage"] == "Pre-Trial" for t in self.adapters["GPT"].calls))
        directory = self.app.store.directory(self.identity)
        self.assertEqual(2, len(list((directory / "trial/dossier").rglob("court-dossier.v*.md"))))


if __name__ == "__main__":
    unittest.main()
