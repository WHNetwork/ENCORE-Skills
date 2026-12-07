import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from encore.adapters import MockAdapter
from encore.core import EncoreError
from encore.orchestrator import Orchestrator
from encore.storage import atomic_json

HUMAN = ("HumanTester", "Synthetic human instruction")


class OrchestrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="encore 合成 ")
        self.root = Path(self.tmp.name)
        self.adapters = {a: MockAdapter(a) for a in ("Carbon", "GPT")}
        self.app = Orchestrator(self.root / "projects", self.adapters)
        self.identity = "SYNTHETIC-PROJECT"
        self.app.create({"question": "Synthetic research question", "goal": "Test collaboration"},
                        *HUMAN, self.identity, mock=True)

    def tearDown(self):
        self.tmp.cleanup()

    def reviewed(self):
        self.app.research(self.identity)
        self.app.review(self.identity)
        return self.app.release_reviews(self.identity)

    def ready(self, organizer="GPT"):
        self.reviewed()
        return self.app.prepare_summary(self.identity, *HUMAN, organizer)

    def test_01_both_platforms_start_and_preserve_equal_roles(self):
        p = self.app.research(self.identity)
        self.assertEqual("INDEPENDENT_RESEARCH", p["state"])
        self.assertEqual("COMPLETED", p["batches"][-1]["status"])
        self.assertEqual({("Carbon", "antigravity"), ("GPT", "codex")},
                         {(m["agent"], m["platform"]) for m in p["runtime_metadata"]})

    def test_02_only_codex_pauses(self):
        self.adapters["Carbon"].available = False
        p = self.app.research(self.identity)
        self.assertEqual("PAUSED", p["state"])
        self.assertEqual([], self.adapters["GPT"].calls)
        self.assertEqual("INDEPENDENT_RESEARCH", p["pause"]["state"])

    def test_03_only_antigravity_pauses_and_restores_interrupted_stage(self):
        self.adapters["GPT"].available = False
        self.assertEqual("PAUSED", self.app.research(self.identity)["state"])
        self.adapters["GPT"].available = True
        self.assertEqual("INDEPENDENT_RESEARCH", self.app.resume(self.identity, *HUMAN)["state"])
        self.assertEqual(2, len(self.app.research(self.identity)["reports"]))

    def test_04_independent_inputs_are_baseline_even_after_peer_submits(self):
        p = self.app.research(self.identity)
        for t in p["tasks"].values():
            self.assertEqual({"human"}, {r["owner"] for r in t["input_manifest"]})
            payload = json.loads((self.app.store.directory(self.identity) / t["workspace"] / "task.json").read_text(encoding="utf-8"))
            self.assertEqual(t["input_manifest"], payload["inputs"])

    def test_05_partial_review_cannot_release_or_leak_indirect_outputs(self):
        self.app.research(self.identity)
        self.adapters["GPT"].failure = "TIMED_OUT"
        p = self.app.review(self.identity)
        first = next(r for r in p["reports"] if r["stage"] == "Cross Review")
        self.assertEqual("PARTIALLY_SUBMITTED", p["batches"][-1]["status"])
        with self.assertRaises(EncoreError):
            self.app.release_reviews(self.identity)
        with self.assertRaises(EncoreError):
            self.app.material(self.identity, "GPT", first["path"])
        out = self.root / "gpt.zip"
        self.app.export(self.identity, out, *HUMAN, agent="GPT")
        with ZipFile(out) as z:
            self.assertNotIn(first["path"], z.namelist())
            self.assertNotIn("project.json", z.namelist())
        with self.assertRaises(EncoreError):
            self.app.follow_up(self.identity, *HUMAN)
        self.adapters["GPT"].failure = None
        p = self.app.review(self.identity, retry=True)
        last = self.adapters["GPT"].calls[-1]
        self.assertFalse(any(r["origin_stage"] == "Cross Review" for r in last["input_manifest"]))
        self.assertEqual("SUBMITTED", p["batches"][-1]["status"])

    def test_06_both_review_reports_release_together(self):
        p = self.reviewed()
        reviews = [r for r in p["reports"] if r["stage"] == "Cross Review"]
        self.assertEqual(2, len(reviews))
        self.assertTrue(all(r["released"] for r in reviews))
        self.assertEqual(1, len({r["release_reference"] for r in reviews}))
        for r in reviews:
            self.app.material(self.identity, "GPT" if r["agent"] == "Carbon" else "Carbon", r["path"])

    def test_07_follow_up_has_no_fixed_round_limit(self):
        self.reviewed()
        for n in range(1, 7):
            p = self.app.follow_up(self.identity, *HUMAN)
            self.assertEqual(n, p["rounds"]["follow-up"])
            self.assertEqual("WAITING_FOR_HUMAN_DECISION", p["state"])
            self.assertTrue(all(p["reports"][-1]["progress"].values()))

    def test_08_round_waits_for_human_and_respects_selected_agent(self):
        self.reviewed()
        p = self.app.follow_up(self.identity, *HUMAN, agents=["GPT", "GPT"])
        self.assertEqual(1, len(p["batches"][-1]["tasks"]))
        with self.assertRaises(EncoreError):
            self.app.run(self.identity)
        with self.assertRaises(EncoreError):
            self.app.follow_up(self.identity, None, None)

    def test_09_independent_then_joint_reuses_research(self):
        first = self.app.joint(self.identity, *HUMAN)
        self.assertEqual("Independent Research", first["batches"][-1]["stage"])
        p = self.app.joint(self.identity, *HUMAN)
        self.assertEqual("WAITING_FOR_HUMAN_DECISION", p["state"])
        self.assertEqual(2, sum(r["stage"] == "Independent Research" for r in p["reports"]))
        self.assertFalse(p["exceptions"])
        self.assertTrue(any(r["owner"] == "Carbon" for r in self.adapters["GPT"].calls[-1]["input_manifest"]))

    def test_10_direct_joint_records_exception_and_actual_contribution_dependency(self):
        self.adapters["Carbon"].failure = "FAILED"
        p = self.app.joint(self.identity, *HUMAN, mode="DIRECT_JOINT")
        self.assertEqual([], self.adapters["GPT"].calls)
        self.assertEqual("PE-001", p["exceptions"][0]["id"])
        self.adapters["Carbon"].failure = None
        p = self.app.run(self.identity, retry=True)
        self.assertEqual("WAITING_FOR_HUMAN_DECISION", p["state"])
        self.assertTrue(all(r["origin"] == "JOINT_EXPLORATION" for r in p["reports"]))
        self.assertTrue(any(r["owner"] == "Carbon" for r in self.adapters["GPT"].calls[-1]["input_manifest"]))

    def test_11_organizer_required_and_stale_summary_cannot_be_used(self):
        self.reviewed()
        p = self.app.prepare_summary(self.identity, *HUMAN)
        self.assertIsNone(p["organizer"])
        with self.assertRaises(EncoreError):
            self.app.human_review(self.identity, *HUMAN)
        p = self.app.prepare_summary(self.identity, *HUMAN, "Carbon")
        self.assertTrue(p["summary"])
        self.app.follow_up(self.identity, *HUMAN)
        p = self.app.prepare_summary(self.identity, *HUMAN)
        self.assertIsNone(p["summary"])
        with self.assertRaises(EncoreError):
            self.app.human_review(self.identity, *HUMAN)

    def test_12_human_decision_only_after_synthesis(self):
        with self.assertRaises(EncoreError):
            self.app.decision(self.identity, "ADOPT_GPT", "test", *HUMAN)
        self.ready()
        p = self.app.human_review(self.identity, *HUMAN)
        self.assertEqual("HUMAN_REVIEW", p["state"])
        self.assertEqual([], p["decisions"])
        with self.assertRaises(EncoreError):
            self.app.decision(self.identity, "ADOPT_GPT", "test", "GPT", "Agent sign")
        self.assertEqual("ADOPTED", self.app.decision(self.identity, "ADOPT_GPT", "human test decision", *HUMAN)["state"])

    def test_13_exception_is_supplied_to_organizer(self):
        self.app.research(self.identity)
        self.app.override(self.identity, "cross-review", "Synthetic exception", "project", *HUMAN)
        p = self.app.prepare_summary(self.identity, *HUMAN, "GPT")
        t = p["tasks"][p["batches"][-1]["tasks"][0]]
        payload = json.loads((self.app.store.directory(self.identity) / t["workspace"] / "task.json").read_text(encoding="utf-8"))
        self.assertEqual("PE-001", payload["project_context"]["exceptions"][0]["id"])
        self.assertTrue(any(r["kind"] == "procedure-exception" for r in t["input_manifest"]))

    def test_direct_joint_does_not_implicitly_skip_cross_review(self):
        self.app.joint(self.identity, *HUMAN, mode="DIRECT_JOINT")
        with self.assertRaises(EncoreError):
            self.app.prepare_summary(self.identity, *HUMAN, "GPT")
        self.app.review(self.identity, operator=HUMAN[0], statement=HUMAN[1])
        self.app.release_reviews(self.identity)
        self.assertTrue(self.app.prepare_summary(self.identity, *HUMAN, "GPT")["summary"])

    def test_unfinished_human_question_blocks_final_decision(self):
        self.ready()
        self.app.human_review(self.identity, *HUMAN)
        self.adapters["GPT"].failure = "TIMED_OUT"
        self.app.question(self.identity, "GPT", *HUMAN)
        with self.assertRaises(EncoreError):
            self.app.decision(self.identity, "ADOPT_GPT", "test", *HUMAN)
        self.adapters["GPT"].failure = None
        self.app.run(self.identity, retry=True)
        self.assertEqual("ADOPTED", self.app.decision(self.identity, "ADOPT_GPT", "test", *HUMAN)["state"])

    def test_14_completed_tasks_never_repeat_on_retry(self):
        self.adapters["GPT"].failure = "TIMED_OUT"
        self.app.research(self.identity)
        self.adapters["GPT"].failure = None
        self.app.research(self.identity, retry=True)
        p = self.app.research(self.identity, retry=True)
        self.assertEqual(1, len(self.adapters["Carbon"].calls))
        self.assertEqual(2, len(self.adapters["GPT"].calls))
        self.assertEqual(2, len(p["reports"]))
        self.assertEqual(2, p["tasks"]["B0001-GPT"]["attempts"])

    def test_15_changed_model_keeps_identity_and_reports_original_versions(self):
        self.adapters["Carbon"].model = self.adapters["GPT"].model = "same-model"
        self.app.research(self.identity)
        p = self.reviewed()
        directory = self.app.store.directory(self.identity)
        originals = {r["path"]: (directory / r["path"]).read_bytes() for r in p["reports"]}
        self.app.follow_up(self.identity, *HUMAN)
        for path, content in originals.items():
            self.assertEqual(content, (directory / path).read_bytes())
        self.assertEqual({"same-model"}, {m["model"] for m in p["runtime_metadata"]})

    def test_16_automated_without_execute_is_read_only(self):
        other = "SYNTHETIC-NATIVE"
        self.app.create({"question": "test", "goal": "test"}, *HUMAN, other)
        before = (self.app.store.directory(other) / "project.json").read_bytes()
        for method, args in [(self.app.research, ()), (self.app.review, ()), (self.app.run, ()),
                             (self.app.follow_up, HUMAN), (self.app.prepare_summary, HUMAN),
                             (self.app.joint, HUMAN), (self.app.question, ("GPT", *HUMAN))]:
            p = method(other, *args)
            self.assertTrue(p["execution_required"])
        self.assertEqual(before, (self.app.store.directory(other) / "project.json").read_bytes())
        self.assertFalse(list(self.app.store.directory(other).rglob("task.json")))

    def test_17_platform_specific_skill_registry_keeps_availability_separate(self):
        registry = self.root / "registry.json"
        atomic_json(registry, {"skills": [{"id": "fixture:codex-only", "name": "synthetic-math",
            "description": "mathematical checks", "intended_capabilities": ["Mathematical Reasoning"],
            "availability": {"codex": "NOT_INSTALLED"}, "supported_platforms": ["codex"], "local_path": None,
            "trust_status": "REVIEW_REQUIRED"}]})
        other = "SYNTHETIC-SKILLS"
        self.app.create({"question": "test", "goal": "test", "registries": {a: str(registry) for a in self.adapters},
                         "capabilities": {a: ["Mathematical Reasoning"] for a in self.adapters}}, *HUMAN, other, mock=True)
        p = self.app.research(other)
        routes = {t["agent"]: t["skill_route"] for t in p["tasks"].values()}
        self.assertEqual("NOT_FOUND", routes["GPT"]["alternatives"][0]["status"])
        self.assertEqual("INCOMPATIBLE", routes["Carbon"]["alternatives"][0]["status"])
        self.assertTrue(all(not r["errors"] for r in routes.values()))

    def test_18_full_simulation_exports_single_state_and_no_duplicate_evidence_registry(self):
        self.reviewed()
        self.app.follow_up(self.identity, *HUMAN)
        self.app.joint(self.identity, *HUMAN)
        self.app.prepare_summary(self.identity, *HUMAN, "GPT")
        self.app.human_review(self.identity, *HUMAN)
        self.app.question(self.identity, "Carbon", *HUMAN)
        self.app.decision(self.identity, "ADOPT_JOINT", "Synthetic decision", *HUMAN)
        final = self.app.archive(self.identity, *HUMAN)
        self.assertEqual("ARCHIVED", final["state"])
        exported = self.app.export(self.identity, self.root / "archive.zip", *HUMAN)
        with ZipFile(exported["path"]) as z:
            names = z.namelist()
            self.assertIn("project.json", names)
            self.assertIn("events.jsonl", names)
            self.assertNotIn("evidence/registry.json", names)
            self.assertFalse(any("checkpoint" in n or "checksum" in n for n in names))
