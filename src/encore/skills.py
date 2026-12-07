"""Use the v0.3 tools directly; there is no second Skill registry or router."""
import sys
from pathlib import Path

from .core import SKILL

sys.path.insert(0, str(SKILL / "scripts"))
from discover_skills import discover
from route_skills import route
from skill_invocations import validate_record
from skill_support import load_json


def discover_local(sources=None, cwd=None):
    path = Path(sources) if sources else SKILL / "config/platform-sources.yaml"
    return discover(load_json(path), path.parent, cwd)


def route_task(registry, task, project, inputs):
    request = {"project_id": project["id"], "task": task["purpose"], "problem": project["spec"]["question"],
               "purpose": task["purpose"], "expected_output": task["document_type"], "agent": task["agent"],
               "platform": task["platform"], "stage": task["stage"], "project_state": project["state"],
               "authorization_reference": task["authorization_reference"], "platforms_available": True,
               "permissions_confirmed": project["spec"].get("skill_permissions", {}).get(task["agent"]) is True,
               "capabilities": task.get("capabilities", []), "research_domains": project["spec"].get("research_domains", []),
               "round": task["round"], "authorized_inputs": [i["path"] for i in inputs], "inputs": inputs,
               "human_task_reference": task["authorization_reference"]}
    return route(registry, request)
