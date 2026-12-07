import tempfile
from pathlib import Path
import unittest

from skill_fixtures import make_skill, request
from route_skills import route


class SkillRoutingTests(unittest.TestCase):
    def test_04_both_agents_use_same_skill_with_independent_purposes(self):
        with tempfile.TemporaryDirectory() as directory:
            skill = make_skill(Path(directory))
            a, b = request("Carbon"), request("GPT")
            a["purpose"] = "Explore and test mechanism A"
            b["purpose"] = "Explore and test mechanism B"
            first, second = route({"skills": [skill]}, a), route({"skills": [skill]}, b)
            self.assertEqual("READY", first["status"])
            self.assertEqual("READY", second["status"])
            self.assertEqual(first["selected_skill"]["id"], second["selected_skill"]["id"])
            self.assertNotEqual(first["purpose"], second["purpose"])
            self.assertIn("/math-reasoning", first["host_handoff"])
            self.assertIn("$math-reasoning", second["host_handoff"])
            self.assertFalse(first["executed"])

    def test_routing_uses_task_capabilities_not_fixed_research_topic(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            math = make_skill(root)
            literature = make_skill(root, "literature-search")
            literature["intended_capabilities"] = ["Literature Review"]
            task = request()
            task["capabilities"] = ["Literature Review"]
            result = route({"skills": [math, literature]}, task)
            self.assertEqual("literature-search", result["selected_skill"]["name"])

    def test_ready_alternative_before_more_relevant_unavailable_candidate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first, second = make_skill(root, "math-primary"), make_skill(root, "math-alternative")
            first["availability"]["codex"] = "DISCOVERED_NEEDS_ACTIVATION"
            result = route({"skills": [first, second]}, request())
            self.assertEqual("math-alternative", result["selected_skill"]["name"])
            self.assertEqual("NEEDS_ACTIVATION", result["alternatives"][0]["status"])

    def test_no_matching_skill_discloses_native_fallback(self):
        result = route({"skills": []}, request())
        self.assertEqual("NO_READY_SKILL", result["status"])
        self.assertIn("未调用外部 Skill", result["fallback"])

    def test_stage_restriction_and_human_trial_instruction(self):
        with tempfile.TemporaryDirectory() as directory:
            skill = make_skill(Path(directory))
            skill["applicable_stages"] = ["Independent Research"]
            trial = request(stage="Human Review")
            self.assertEqual("BLOCKED_CONTEXT", route({"skills": [skill]}, trial)["status"])
            trial["human_task_reference"] = "synthetic-human-investigation"
            self.assertEqual("NO_READY_SKILL", route({"skills": [skill]}, trial)["status"])


if __name__ == "__main__":
    unittest.main()
