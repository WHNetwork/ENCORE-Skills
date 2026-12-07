"""End-to-end tests of ENCORE's own tools with synthetic local Skill files."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from skill_fixtures import make_skill, request, record

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class CliWorkflowTests(unittest.TestCase):
    def test_local_discovery_registry_routing_and_record_workflow(self):
        with tempfile.TemporaryDirectory(prefix="encore test ") as directory:
            root = Path(directory)
            make_skill(root / "合成技能")

            def write(name, value):
                path = root / name
                path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
                return str(path)

            def run(script, *args, expected=0):
                result = subprocess.run([sys.executable, "-X", "utf8", str(SCRIPTS / script), *args], cwd=root,
                                        capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(expected, result.returncode, result.stdout + result.stderr)
                return result

            sources = write("sources.yaml", {"sources": [{"id": "fixture", "path": "合成技能", "scope": "project", "platforms": ["codex"]}]})
            discovery = str(root / "discovery.json")
            run("discover_skills.py", "--sources", sources, "--output", discovery)
            data = json.loads(Path(discovery).read_text(encoding="utf-8"))
            skill = data["skills"][0]
            skill["intended_capabilities"] = ["Mathematical Reasoning"]
            previous = write("curation.json", data)
            confirmations = write("confirmations.json", {"confirmations": [{"id": skill["id"], "platform": "codex", "availability": "AVAILABLE", "reference": "synthetic-host-list", "trust_status": "TRUSTED", "review_reference": "synthetic-review", "dependencies": {"status": "SATISFIED"}}]})
            registry = str(root / "registry.json")
            run("generate_registry.py", "--discovery", discovery, "--previous", previous, "--confirmations", confirmations, "--output", registry)
            routed = run("route_skills.py", "--registry", registry, "--request", write("task.json", request()))
            self.assertEqual("READY", json.loads(routed.stdout)["status"])
            self.assertFalse(json.loads(routed.stdout)["executed"])
            reviewed = run("validate_skill.py", skill["local_path"])
            self.assertEqual("REVIEW_REQUIRED", json.loads(reviewed.stdout)["trust_status"])
            attempt = write("attempt.json", record())
            run("skill_invocations.py", "record", "--input", attempt, "--output", str(root / "SK-GP-001.json"))
            index = write("index.json", {"expected_invocation_ids": ["SK-GP-001"], "record_files": ["SK-GP-001.json"]})
            run("skill_invocations.py", "validate", "--index", index)
            missing = write("missing.json", {"expected_invocation_ids": ["SK-GP-001"], "record_files": []})
            failed = run("skill_invocations.py", "validate", "--index", missing, expected=1)
            self.assertIn("missing invocation record", failed.stdout)
            run("discover_skills.py", "--sources", sources, "--output", discovery, expected=2)


if __name__ == "__main__":
    unittest.main()
