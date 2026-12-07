import tempfile
from pathlib import Path
import unittest

from skill_fixtures import make_skill
from discover_skills import discover
from generate_registry import generate
from skill_support import emit, frontmatter


class SkillDiscoveryTests(unittest.TestCase):
    def test_01_installed_metadata_without_script_execution(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_skill(root)
            scripts = root / "math-reasoning/scripts"
            scripts.mkdir()
            (scripts / "must_not_run.py").write_text("raise RuntimeError('external script executed')", encoding="utf-8")
            result = discover({"sources": [{"id": "local", "path": str(root), "scope": "project", "platforms": ["codex"]}]}, root)
            self.assertEqual([], result["diagnostics"])
            skill = result["skills"][0]
            self.assertEqual("math-reasoning", skill["name"])
            self.assertIn("Mathematical reasoning and proof.", skill["description"])
            self.assertTrue(Path(skill["local_path"]).is_file())
            self.assertEqual({"codex": "DISCOVERED_NEEDS_ACTIVATION"}, skill["availability"])
            self.assertTrue(skill["has_scripts"])

    def test_02_missing_root_is_unavailable(self):
        with tempfile.TemporaryDirectory() as directory:
            result = discover({"sources": [{"id": "absent", "path": "missing", "platforms": ["codex"]}]}, directory)
            self.assertEqual([], result["skills"])
            self.assertEqual("NOT_FOUND", result["diagnostics"][0]["status"])

    def test_03_platforms_remain_separate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_skill(root / "codex")
            result = discover({"sources": [
                {"id": "codex", "path": "codex", "scope": "user", "platforms": ["codex"]},
                {"id": "carbon", "path": "carbon", "scope": "user", "platforms": ["antigravity"]}]}, root)
            self.assertEqual(1, len(result["skills"]))
            self.assertNotIn("antigravity", result["skills"][0]["availability"])
            self.assertEqual("NOT_FOUND", result["diagnostics"][0]["status"])

    def test_external_checkout_not_installed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_skill(root)
            result = discover({"sources": [{"id": "external", "path": str(root), "scope": "external", "platforms": ["codex"]}]}, root)
            self.assertEqual("NOT_INSTALLED", result["skills"][0]["availability"]["codex"])
            with self.assertRaises(ValueError):
                generate(result, confirmations={"confirmations": [{"id": result["skills"][0]["id"], "platform": "codex", "availability": "AVAILABLE", "reference": "incorrect"}]})

    def test_rescan_preserves_curation_but_resets_trust(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            old = make_skill(root)
            current = discover({"sources": [{"id": "fixture", "path": str(root), "platforms": ["codex", "antigravity"]}]}, root)
            registry = generate(current, {"skills": [old]})
            self.assertEqual(["Mathematical Reasoning"], registry["skills"][0]["intended_capabilities"])
            self.assertEqual("REVIEW_REQUIRED", registry["skills"][0]["trust_status"])
            self.assertEqual("DISCOVERED_NEEDS_ACTIVATION", registry["skills"][0]["availability"]["codex"])

    def test_scalar_forms_and_duplicate_errors(self):
        for description, expected in [('"A # B"', "A # B"), ("'It''s useful'", "It's useful"), ("|\n  first\n  second", "first\nsecond")]:
            meta = frontmatter(f"---\nname: math\ndescription: {description}\nmetadata:\n  version: '1'\n---\n")
            self.assertEqual(expected, meta["description"])
        with self.assertRaises(ValueError):
            frontmatter("---\nname: math\nname: other\ndescription: x\n---\n")

    def test_dependency_confirmation_is_scoped_to_one_platform(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_skill(root)
            discovery = discover({"sources": [{"id": "fixture", "path": str(root), "platforms": ["codex", "antigravity"]}]}, root)
            identity = discovery["skills"][0]["id"]
            result = generate(discovery, confirmations={"confirmations": [{"id": identity, "platform": "codex", "availability": "AVAILABLE", "reference": "synthetic-session", "dependencies": {"status": "SATISFIED"}}]})
            dependency = result["skills"][0]["dependencies"]
            self.assertEqual("SATISFIED", dependency["by_platform"]["codex"]["status"])
            self.assertNotIn("antigravity", dependency["by_platform"])
            self.assertEqual("UNKNOWN", dependency["status"])

    def test_output_never_overwrites_existing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "existing.json"
            path.write_text("original", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                emit({"changed": True}, path)
            self.assertEqual("original", path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
