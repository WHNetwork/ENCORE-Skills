import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def test_cli_end_to_end_and_dry_run_without_real_ai(self):
        with tempfile.TemporaryDirectory(prefix="encore CLI 中文 ") as tmp:
            root = Path(tmp)
            spec = root / "spec.json"
            spec.write_text(json.dumps({"question": "SYNTHETIC CLI test", "goal": "No real research or AI calls"}), encoding="utf-8")
            cases = root / "cases"

            def run(*arguments, expected=0):
                result = subprocess.run([sys.executable, "-X", "utf8", str(REPO / "encore.py"), "--cases-root", str(cases), *arguments], capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(expected, result.returncode, result.stdout + result.stderr)
                return json.loads(result.stdout)

            base = ("case", "create", "--spec", str(spec), "--id", "SYNTHETIC-CLI", "--mock", "--human", "HumanTester", "--statement", "Synthetic CLI authorization")
            preview = run(*base, "--dry-run")
            self.assertFalse(preview["files_created"])
            self.assertFalse(cases.exists())
            run(*base)
            self.assertEqual("INVESTIGATION_COMPLETED", run("case", "investigate", "SYNTHETIC-CLI")["state"])
            self.assertEqual("PROSECUTION_SUBMITTED", run("case", "prosecute", "SYNTHETIC-CLI")["state"])
            run("case", "unseal", "SYNTHETIC-CLI")
            human_args = ("--human", "HumanTester", "--statement", "Synthetic human next step")
            run("case", "supplement", "SYNTHETIC-CLI", *human_args)
            run("case", "joint", "SYNTHETIC-CLI", *human_args)
            run("case", "prepare-trial", "SYNTHETIC-CLI", "--drafter", "carbon", *human_args)
            trial = run("case", "trial", "SYNTHETIC-CLI", *human_args)
            self.assertEqual("WAITING_FOR_HUMAN_VERDICT", trial["state"])
            run("case", "verdict", "SYNTHETIC-CLI", "--decision", "ADOPT_JOINT", "--reason", "synthetic decision only", *human_args)
            archived = run("case", "archive", "SYNTHETIC-CLI", *human_args)
            self.assertEqual("ARCHIVED", archived["state"])
            self.assertEqual("MOCK", archived["execution_mode"])

    def test_state_transition_cannot_start_verdict_at_case_creation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec = root / "spec.json"
            spec.write_text('{"question":"synthetic","goal":"test"}', encoding="utf-8")
            base = [sys.executable, "-X", "utf8", str(REPO / "encore.py"), "--cases-root", str(root / "cases"), "case"]
            subprocess.run([*base, "create", "--spec", str(spec), "--id", "SYNTHETIC-EARLY", "--mock", "--human", "HumanTester", "--statement", "synthetic"], capture_output=True, check=True)
            result = subprocess.run([*base, "verdict", "SYNTHETIC-EARLY", "--decision", "ADOPT_GPT", "--reason", "synthetic", "--human", "HumanTester", "--statement", "synthetic"], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(2, result.returncode)
            self.assertIn("active human trial", result.stdout)


if __name__ == "__main__":
    unittest.main()
