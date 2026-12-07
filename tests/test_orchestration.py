from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from encore.adapters import ManualHandoffAdapter, MockAdapter
from encore.core import EncoreError, move
from encore.orchestrator import Orchestrator
from encore.storage import atomic_json, read_json


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="ENCORE 合成 ")
        self.root = Path(self.temp.name)
        self.adapters = {agent: MockAdapter(agent) for agent in ("Carbon", "GPT")}
        self.app = Orchestrator(self.root / "cases", self.adapters)
        self.identity = "SYNTHETIC-CASE"
        self.spec = {"question": "SYNTHETIC: compare two test mechanisms", "goal": "exercise RJF, no real research", "research_mode": "STANDARD"}
        self.app.create(self.spec, "HumanTester", "Synthetic test authorization", self.identity, mock=True)

    def tearDown(self):
        self.temp.cleanup()

    def reviewed(self):
        self.app.investigate(self.identity)
        self.app.prosecute(self.identity)
        return self.app.unseal(self.identity)

    def ready(self):
        self.reviewed()
        return self.app.prepare_trial(self.identity, "HumanTester", "Prepare synthetic trial", "Carbon")

    def test_01_both_platforms_investigate_same_baseline_in_isolation(self):
        case = self.app.investigate(self.identity)
        self.assertEqual("INVESTIGATION_COMPLETED", case["state"])
        self.assertEqual(2, len(case["reports"]))
        tasks = list(case["tasks"].values())
        self.assertEqual([r["sha256"] for r in tasks[0]["input_manifest"]], [r["sha256"] for r in tasks[1]["input_manifest"]])
        self.assertTrue(all(row["kind"] == "baseline" for row in tasks[1]["input_manifest"]))

    def test_02_only_codex_suspends_no_substitution(self):
        self.adapters["Carbon"].available = False
        case = self.app.investigate(self.identity)
        self.assertEqual("SUSPENDED_PLATFORM_UNAVAILABLE", case["state"])
        self.assertEqual([], self.adapters["GPT"].calls)

    def test_03_only_antigravity_suspends_no_substitution(self):
        self.adapters["GPT"].available = False
        case = self.app.investigate(self.identity)
        self.assertEqual("SUSPENDED_PLATFORM_UNAVAILABLE", case["state"])
        self.assertEqual([], self.adapters["Carbon"].calls)

    def test_04_half_submitted_prosecution_cannot_unseal(self):
        self.app.investigate(self.identity)
        self.adapters["GPT"].failure = "TIMED_OUT"
        case = self.app.prosecute(self.identity)
        self.assertEqual("PROSECUTION_PARTIALLY_SUBMITTED", case["state"])
        with self.assertRaises(EncoreError):
            self.app.unseal(self.identity)

    def test_05_two_submissions_are_released_together(self):
        self.app.investigate(self.identity)
        sealed = self.app.prosecute(self.identity)
        self.assertEqual("PROSECUTION_SUBMITTED", sealed["state"])
        self.assertTrue(all(not r["released"] for r in sealed["reports"] if r["stage"] == "Prosecution"))
        unsealed = self.app.unseal(self.identity)
        self.assertEqual("PROSECUTION_UNSEALED", unsealed["state"])
        self.assertTrue(all(r["released"] for r in unsealed["reports"]))

    def test_06_sealed_content_and_export_are_filtered_and_denial_logged(self):
        self.app.investigate(self.identity)
        case = self.app.prosecute(self.identity)
        carbon = next(r for r in case["reports"] if r["stage"] == "Prosecution" and r["agent"] == "Carbon")
        with self.assertRaises(EncoreError):
            self.app.material(self.identity, "GPT", carbon["path"])
        zip_path = self.root / "gpt-view.zip"
        self.app.export(self.identity, zip_path, "HumanTester", "Export only GPT's synthetic view", "GPT")
        with ZipFile(zip_path) as archive:
            self.assertNotIn(carbon["path"], archive.namelist())
            self.assertNotIn("case.json", archive.namelist())
        events = self.app.store.events(self.app.store.directory(self.identity))
        self.assertIn("MATERIAL_ACCESS_DENIED", [e["type"] for e in events])
        for task in case["tasks"].values():
            if task["stage"] == "Prosecution":
                self.assertFalse(any(row["origin_stage"] == "Prosecution" for row in task["input_manifest"]))

    def test_07_supplementary_rounds_wait_for_human_without_fixed_limit(self):
        self.reviewed()
        for round_number in range(1, 5):
            case = self.app.supplement(self.identity, "HumanTester", f"Synthetic round {round_number}")
            self.assertEqual(round_number, case["supplement_round"])
            self.assertEqual("WAITING_FOR_HUMAN_DECISION", case["state"])
            with self.assertRaises(EncoreError):
                self.app.run(self.identity)

    def test_08_drafter_is_explicit_and_only_named_role_runs(self):
        self.reviewed()
        case = self.app.prepare_trial(self.identity, "HumanTester", "Enter pretrial without drafter")
        self.assertEqual("WAITING_FOR_DRAFTER", case["state"])
        before = len(self.adapters["GPT"].calls)
        case = self.app.prepare_trial(self.identity, "HumanTester", "Carbon drafts", "Carbon")
        self.assertEqual("READY_FOR_TRIAL", case["state"])
        self.assertEqual(before, len(self.adapters["GPT"].calls))
        self.assertEqual("Carbon", case["drafter"]["agent"])

    def test_09_direct_joint_skips_independent_prestudy_honestly(self):
        case = self.app.joint(self.identity, "HumanTester", "Direct joint synthetic study", "DIRECT_JOINT")
        self.assertEqual("INVESTIGATION_COMPLETED", case["state"])
        self.assertEqual({"Joint"}, {r["stage"] for r in case["reports"]})
        self.assertEqual({"JOINT_EXPLORATION"}, {r["origin"] for r in case["reports"]})
        self.assertEqual("joint-prestudy", case["waivers"][0]["rule"])
        self.assertEqual(2, len(case["reports"]))
        gpt = next(t for t in case["tasks"].values() if t["agent"] == "GPT")
        self.assertTrue(any(row["owner"] == "Carbon" for row in gpt["input_manifest"]))

    def test_10_independent_then_joint_keeps_originals_without_repeating(self):
        self.app.joint(self.identity, "HumanTester", "Default A mode")
        case = self.app.joint(self.identity, "HumanTester", "Continue jointly using existing independent work")
        self.assertEqual(2, sum(r["stage"] == "Investigation" for r in case["reports"]))
        self.assertEqual(2, sum(r["stage"] == "Joint" for r in case["reports"]))

    def test_11_procedure_waiver_is_in_final_dossier_and_no_fake_unseal(self):
        self.app.investigate(self.identity)
        self.app.waive(self.identity, "prosecution", "Synthetic procedure exception", "whole prosecution", "HumanTester", "Waive the whole prosecution for this synthetic case")
        case = self.app.prepare_trial(self.identity, "HumanTester", "Prepare with disclosed waiver", "GPT")
        text = (self.app.store.directory(self.identity) / case["dossier"]).read_text(encoding="utf-8")
        self.assertIn("WR-001", text)
        self.assertIn("Synthetic procedure exception", text)
        self.assertFalse(any(e["type"] == "REPORTS_UNSEALED" for e in self.app.store.events(self.app.store.directory(self.identity))))

    def test_12_timeout_does_not_complete_case_or_duplicate_successful_report(self):
        self.adapters["GPT"].failure = "TIMED_OUT"
        case = self.app.investigate(self.identity)
        self.assertEqual("INVESTIGATION_IN_PROGRESS", case["state"])
        self.adapters["GPT"].failure = None
        case = self.app.investigate(self.identity, retry=True)
        self.assertEqual("INVESTIGATION_COMPLETED", case["state"])
        self.assertEqual(1, len(self.adapters["Carbon"].calls))

    def test_13_checkpoint_restores_view_after_interrupted_atomic_update(self):
        case = self.app.investigate(self.identity)
        directory = self.app.store.directory(self.identity)
        (directory / "case.json").write_text('{"state":', encoding="utf-8")
        with (directory / "logs/events.jsonl").open("ab") as stream:
            stream.write(b'{"seq":')
        recovered = self.app.status(self.identity)
        self.assertEqual(case["state"], recovered["state"])
        self.assertEqual(case["reports"], recovered["reports"])
        self.app.prosecute(self.identity)
        self.assertTrue(list((directory / "logs").glob("interrupted-tail-*.bin")))

    def test_14_duplicate_task_submission_does_not_overwrite(self):
        case = self.app.investigate(self.identity)
        task = next(iter(case["tasks"].values()))
        path = self.app.store.directory(self.identity) / task["workspace"] / "result.json"
        with self.assertRaises(EncoreError):
            self.app.submit(self.identity, task["task_id"], path, "HumanTester", "Duplicate synthetic submission")
        self.assertEqual(2, len(self.app.status(self.identity)["reports"]))

    def test_15_model_change_keeps_role_mapping_and_metadata(self):
        self.adapters["Carbon"].model = "same-model-as-gpt"
        self.adapters["GPT"].model = "same-model-as-gpt"
        case = self.app.investigate(self.identity)
        self.assertEqual({("Carbon", "antigravity"), ("GPT", "codex")}, {(r["agent"], r["platform"]) for r in case["runtime_metadata"]})
        self.assertEqual({"same-model-as-gpt"}, {r["model"] for r in case["runtime_metadata"]})

    def test_16_no_human_verdict_no_adoption(self):
        self.ready()
        case = self.app.trial(self.identity, "HumanTester", "Start synthetic hearing")
        self.assertEqual("WAITING_FOR_HUMAN_VERDICT", case["state"])
        self.assertEqual([], case["verdicts"])
        with self.assertRaises(EncoreError):
            self.app.verdict(self.identity, "ADOPT_GPT", "synthetic", "GPT", "Agent tried to sign")
        with self.assertRaises(EncoreError):
            move(case, "ARCHIVED")

    def test_17_platform_specific_skill_does_not_fabricate_other_availability(self):
        skill = {"id": "fixture:codex-only", "name": "synthetic-math", "description": "mathematical checks", "intended_capabilities": ["Mathematical Reasoning"], "availability": {"codex": "NOT_INSTALLED"}, "supported_platforms": ["codex"], "local_path": None, "trust_status": "REVIEW_REQUIRED"}
        registry = self.root / "registry.json"
        atomic_json(registry, {"skills": [skill]})
        self.identity = "SYNTHETIC-SKILLS"
        self.app.create({**self.spec, "registries": {"GPT": str(registry), "Carbon": str(registry)}, "capabilities": {a: ["Mathematical Reasoning"] for a in ("GPT", "Carbon")}}, "HumanTester", "Synthetic skills integration", self.identity, mock=True)
        case = self.app.investigate(self.identity)
        routes = {t["agent"]: t["skill_route"] for t in case["tasks"].values()}
        self.assertEqual("NOT_FOUND", routes["GPT"]["alternatives"][0]["status"])
        self.assertEqual("INCOMPATIBLE", routes["Carbon"]["alternatives"][0]["status"])

    def test_18_changed_report_checksum_is_detected_and_logged(self):
        case = self.app.investigate(self.identity)
        path = self.app.store.directory(self.identity) / case["reports"][0]["path"]
        path.write_text("# Changed synthetic report", encoding="utf-8")
        with self.assertRaises(EncoreError):
            self.app.status(self.identity)
        self.assertEqual("INTEGRITY_MISMATCH", self.app.store.events(self.app.store.directory(self.identity))[-1]["type"])

    def test_full_end_to_end_simulation_archives_all_materials(self):
        self.reviewed()
        self.app.supplement(self.identity, "HumanTester", "Run synthetic supplementary investigation")
        self.app.joint(self.identity, "HumanTester", "Explore synthetic mechanism jointly")
        self.app.prepare_trial(self.identity, "HumanTester", "GPT drafts full source dossier", "GPT")
        self.app.trial(self.identity, "HumanTester", "Review synthetic evidence")
        self.app.question(self.identity, "Carbon", "HumanTester", "Explain the unresolved synthetic disagreement")
        self.app.verdict(self.identity, "ADOPT_JOINT", "Synthetic test decision, not a scientific endorsement", "HumanTester", "Human explicitly adopts the synthetic joint option")
        final = self.app.archive(self.identity, "HumanTester", "Archive this synthetic test")
        self.assertEqual("ARCHIVED", final["state"])
        exported = self.app.export(self.identity, self.root / "archive.zip", "HumanTester", "Export the human-held synthetic archive")
        with ZipFile(exported["path"]) as archive:
            self.assertIn("archive-summary.json", archive.namelist())
            self.assertIn("manifests/checksums.json", archive.namelist())
        self.assertGreater(len(final["reports"]), 8)


if __name__ == "__main__":
    unittest.main()
