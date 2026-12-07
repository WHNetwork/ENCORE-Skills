import tempfile
from pathlib import Path
import unittest

from skill_fixtures import make_skill, request
from route_skills import route


class PlatformCompatibilityTests(unittest.TestCase):
    def test_10_platform_specific_skill_does_not_cross_hosts(self):
        with tempfile.TemporaryDirectory() as directory:
            skill = make_skill(Path(directory), platforms=["codex"])
            self.assertEqual("READY", route({"skills": [skill]}, request("GPT"))["status"])
            result = route({"skills": [skill]}, request("Carbon"))
            self.assertIsNone(result["selected_skill"])
            self.assertEqual("INCOMPATIBLE", result["alternatives"][0]["status"])

    def test_platform_unavailable_suspends_instead_of_substitution(self):
        task = request()
        task["platforms_available"] = False
        self.assertEqual("BLOCKED_CONTEXT", route({"skills": []}, task)["status"])

    def test_role_binding_cannot_be_swapped(self):
        task = request()
        task["agent"] = "Carbon"
        self.assertIn("role/platform mismatch", " ".join(route({"skills": []}, task)["errors"]))

    def test_post_decision_needs_authorized_followup_and_no_human_deferral(self):
        task = request(stage="Post-Decision")
        task["human_decision_reference"] = "synthetic-decision"
        self.assertEqual("BLOCKED_CONTEXT", route({"skills": []}, task)["status"])
        task["human_task_reference"] = "synthetic-human-followup"
        self.assertEqual([], route({"skills": []}, task)["errors"])
        task["project_state"] = "DEFERRED"
        self.assertEqual("BLOCKED_CONTEXT", route({"skills": []}, task)["status"])


if __name__ == "__main__":
    unittest.main()
