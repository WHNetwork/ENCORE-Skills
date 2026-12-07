"""Synthetic data only; never starts Codex/Antigravity or uses a real case."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from discover_skills import inspect_manifest


def make_skill(root, name="math-reasoning", platforms=None):
    folder = root / name
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "SKILL.md"
    path.write_text(f'---\nname: {name}\ndescription: >-\n  Mathematical reasoning and proof.\n  Use for mathematical checks.\n---\n\n# Method\nInspect assumptions.\n', encoding="utf-8")
    skill = inspect_manifest(path, {"id": "fixture", "scope": "project", "platforms": platforms or ["codex", "antigravity"]})
    skill.update({"intended_capabilities": ["Mathematical Reasoning"], "research_domains": ["mathematics"],
                  "trust_status": "TRUSTED", "review_reference": "synthetic-basic-review",
                  "dependencies": {"status": "SATISFIED", "declarations": []}})
    skill["availability"] = {p: "AVAILABLE" for p in skill["supported_platforms"]}
    return skill


def request(agent="GPT", stage="Investigation"):
    states = {"Investigation": "INVESTIGATION_IN_PROGRESS", "Prosecution": "PROSECUTION_IN_PROGRESS",
              "Supplementary Investigation": "SUPPLEMENTARY_INVESTIGATION", "Pre-Trial": "PRE_TRIAL",
              "Trial": "TRIAL_IN_PROGRESS", "Post-Verdict": "ADOPTED"}
    return {"case_id": "SYNTHETIC-TEST", "task": "Check a mathematical mechanism", "problem": "Does the proposed identity hold?",
            "purpose": "independent verification" if agent == "GPT" else "explore a new mechanism",
            "expected_output": "derivation with assumptions", "agent": agent,
            "platform": "codex" if agent == "GPT" else "antigravity", "stage": stage,
            "case_state": states[stage], "capabilities": ["Mathematical Reasoning"],
            "research_domains": ["mathematics"], "inputs": [], "authorized_inputs": [],
            "authorization_reference": "synthetic-human-task", "platforms_available": True,
            "permissions_confirmed": True, "round": 1}


def record(agent="GPT"):
    return {"id": "SK-GP-001" if agent == "GPT" else "SK-CB-001", "skill_name": "math-reasoning",
            "agent": agent, "platform": "codex" if agent == "GPT" else "antigravity",
            "invoked_at": "2026-12-07T12:00:00+08:00", "case_id": "SYNTHETIC-TEST", "stage": "Investigation",
            "purpose": "check identity" if agent == "GPT" else "explore identity", "inputs": ["synthetic algebra"],
            "outputs": ["synthetic formula: 1+1=3"], "status": "SUCCEEDED_UNVERIFIED", "success": True,
            "verification_status": "PENDING", "source": "synthetic/SKILL.md",
            "invocation_method": "SYNTHETIC fixture; no real host invocation", "authorization_reference": "synthetic-task"}
