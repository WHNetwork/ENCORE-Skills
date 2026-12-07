import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def test_cli_full_mock_workflow_and_dry_run(self):
        with tempfile.TemporaryDirectory(prefix="encore CLI 中文 ") as tmp:
            root = Path(tmp)
            spec = root / "spec.json"
            spec.write_text(json.dumps({"question": "SYNTHETIC CLI", "goal": "No real AI"}), encoding="utf-8")
            projects = root / "projects"
            def run(*args, expected=0):
                r = subprocess.run([sys.executable, "-X", "utf8", str(REPO / "encore.py"),
                                    "--projects-root", str(projects), *args], capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(expected, r.returncode, r.stdout + r.stderr)
                return json.loads(r.stdout)
            h = ("--human", "HumanTester", "--statement", "Synthetic human instruction")
            base = ("project", "create", "--spec", str(spec), "--id", "SYNTHETIC-CLI", "--mock", *h)
            self.assertFalse(run(*base, "--dry-run")["files_created"])
            self.assertFalse(projects.exists())
            run(*base)
            run("project", "research", "SYNTHETIC-CLI")
            run("project", "review", "SYNTHETIC-CLI")
            run("project", "release-reviews", "SYNTHETIC-CLI")
            run("project", "follow-up", "SYNTHETIC-CLI", *h)
            run("project", "joint", "SYNTHETIC-CLI", *h)
            run("project", "prepare-summary", "SYNTHETIC-CLI", "--organizer", "Carbon", *h)
            self.assertEqual("HUMAN_REVIEW", run("project", "human-review", "SYNTHETIC-CLI", *h)["state"])
            run("project", "decision", "SYNTHETIC-CLI", "--decision", "ADOPT_JOINT", "--reason", "synthetic", *h)
            final = run("project", "archive", "SYNTHETIC-CLI", *h)
            self.assertEqual("ARCHIVED", final["state"])
            self.assertEqual("MOCK", final["mode"])

    def test_native_without_execute_preserves_state_and_shows_message(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec = Path(tmp) / "spec.json"
            spec.write_text('{"question":"test","goal":"test"}', encoding="utf-8")
            base = [sys.executable, "-X", "utf8", str(REPO / "encore.py"), "--projects-root", str(Path(tmp) / "projects"), "project"]
            subprocess.run([*base, "create", "--id", "SYNTHETIC-NATIVE", "--spec", str(spec),
                            "--human", "HumanTester", "--statement", "Synthetic create"], capture_output=True, check=True)
            r = subprocess.run([*base, "research", "SYNTHETIC-NATIVE"], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(0, r.returncode)
            p = json.loads(r.stdout)
            self.assertTrue(p["execution_required"])
            self.assertIn("--execute", p["message"])
            self.assertEqual("CREATED", p["state"])
            self.assertEqual([], p["tasks"])

    def test_no_obsolete_handoff_or_judicial_commands(self):
        sys.path.insert(0, str(REPO / "src"))
        from encore.cli import parser
        p = parser()
        with self.assertRaises(SystemExit):
            p.parse_args(["case", "create"])
        for name in ("submit", "attest-platform", "investigate", "prosecute", "verdict", "prepare-trial"):
            r = subprocess.run([sys.executable, "-X", "utf8", str(REPO / "encore.py"), "project", name],
                               capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(2, r.returncode)
            self.assertIn("invalid choice", r.stderr)

    def test_early_decision_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec = Path(tmp) / "spec.json"
            spec.write_text('{"question":"test","goal":"test"}', encoding="utf-8")
            base = [sys.executable, "-X", "utf8", str(REPO / "encore.py"), "--projects-root", str(Path(tmp) / "projects"), "project"]
            h = ["--human", "HumanTester", "--statement", "synthetic"]
            subprocess.run([*base, "create", "--id", "SYNTHETIC-EARLY", "--mock", "--spec", str(spec), *h],
                           capture_output=True, check=True)
            r = subprocess.run([*base, "decision", "SYNTHETIC-EARLY", "--decision", "ADOPT_GPT", "--reason", "test", *h],
                               capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(2, r.returncode)
            self.assertIn("human review", r.stdout)
