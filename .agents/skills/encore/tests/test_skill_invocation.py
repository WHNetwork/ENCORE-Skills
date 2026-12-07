import tempfile
from pathlib import Path
import unittest

from skill_fixtures import make_skill, request, record
from route_skills import route
from skill_invocations import validate_record, validate_records


class SkillInvocationTests(unittest.TestCase):
    def test_05_wrong_formula_does_not_become_verified_evidence(self):
        attempt = record()
        self.assertEqual([], validate_record(attempt))
        self.assertEqual("PENDING", attempt["verification_status"])
        attempt["verification_status"] = "SUPPORTED"
        self.assertTrue(any("Evidence review" in e for e in validate_record(attempt)))
        # A real review would supply its method and contrary evidence. This is
        # a synthetic contract check, not a theorem checker or live Evidence run.
        attempt["verification_status"] = "CONTRADICTED"
        attempt["evidence_review"] = {"reviewer": "GPT", "reviewed_at": "2026-12-07T12:01:00+08:00", "method": "integer arithmetic: 1+1=2", "evidence_ids": ["EV-MATH-SYNTHETIC"], "reference": "synthetic-check", "scope": "the displayed identity"}
        self.assertEqual([], validate_record(attempt))

    def test_07_missing_permission_and_dependency_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            skill = make_skill(Path(directory))
            task = request()
            task["permissions_confirmed"] = False
            result = route({"skills": [skill]}, task)
            self.assertIn("permissions", result["alternatives"][0]["reason"])
            task["permissions_confirmed"] = True
            skill["dependencies"] = {"status": "MISSING", "reason": "R is not installed"}
            result = route({"skills": [skill]}, task)
            self.assertIn("R is not installed", result["alternatives"][0]["reason"])

    def test_08_missing_fields_and_missing_entire_record(self):
        attempt = record()
        del attempt["invocation_method"]
        self.assertIn("missing invocation_method", validate_record(attempt))
        errors = validate_records([], ["SK-GP-001"])
        self.assertIn("missing invocation record: SK-GP-001", errors)

    def test_both_agent_records_have_distinct_ids_and_purposes(self):
        carbon, gpt = record("Carbon"), record("GPT")
        self.assertNotEqual(carbon["purpose"], gpt["purpose"])
        self.assertEqual([], validate_records([carbon, gpt], ["SK-CB-001", "SK-GP-001"]))

    def test_failure_requires_explanation_and_success_cannot_be_faked_by_state(self):
        attempt = record()
        attempt.update({"success": False, "status": "FAILED", "outputs": [], "verification_status": "NOT_APPLICABLE"})
        self.assertTrue(validate_record(attempt))
        attempt["failure_reason"] = "permission denied by host"
        self.assertEqual([], validate_record(attempt))
        attempt["success"] = True
        self.assertTrue(validate_record(attempt))

    def test_timezone_and_duplicate_record_validation(self):
        attempt = record()
        attempt["invoked_at"] = "2026-12-07T12:00:00"
        self.assertIn("invoked_at requires timezone", validate_record(attempt))
        self.assertTrue(any("duplicate invocation" in e for e in validate_records([record(), record()])))


if __name__ == "__main__":
    unittest.main()
