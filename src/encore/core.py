"""Shared project states, platform identities and human instructions."""
from datetime import datetime, timezone
from pathlib import Path
import re

REPO = Path(__file__).resolve().parents[2]
SKILL = REPO / ".agents/skills/encore"
ROLES = {"Carbon": "antigravity", "GPT": "codex"}
STAGES = {
    "Independent Research": "INDEPENDENT_RESEARCH",
    "Cross Review": "CROSS_REVIEW",
    "Follow-up Research": "FOLLOW_UP_RESEARCH",
    "Joint Exploration": "JOINT_EXPLORATION",
    "Research Synthesis": "RESEARCH_SYNTHESIS",
    "Human Review": "HUMAN_REVIEW",
}
TRANSITIONS = {
    "CREATED": {"INDEPENDENT_RESEARCH", "JOINT_EXPLORATION"},
    "INDEPENDENT_RESEARCH": {"CROSS_REVIEW", "JOINT_EXPLORATION", "RESEARCH_SYNTHESIS"},
    "CROSS_REVIEW": {"FOLLOW_UP_RESEARCH", "JOINT_EXPLORATION", "RESEARCH_SYNTHESIS"},
    "FOLLOW_UP_RESEARCH": {"WAITING_FOR_HUMAN_DECISION"},
    "JOINT_EXPLORATION": {"WAITING_FOR_HUMAN_DECISION"},
    "WAITING_FOR_HUMAN_DECISION": {"FOLLOW_UP_RESEARCH", "JOINT_EXPLORATION", "CROSS_REVIEW", "RESEARCH_SYNTHESIS"},
    "RESEARCH_SYNTHESIS": {"HUMAN_REVIEW", "FOLLOW_UP_RESEARCH", "JOINT_EXPLORATION"},
    "HUMAN_REVIEW": {"FOLLOW_UP_RESEARCH", "JOINT_EXPLORATION", "ADOPTED", "REJECTED"},
    "PAUSED": set(),
    "ADOPTED": {"ARCHIVED"},
    "REJECTED": {"ARCHIVED"},
    "ARCHIVED": set(),
}
DECISIONS = {"ADOPT_CARBON": "ADOPTED", "ADOPT_GPT": "ADOPTED", "ADOPT_JOINT": "ADOPTED",
             "FOLLOW_UP": "FOLLOW_UP_RESEARCH", "DEFER": "PAUSED", "REJECT": "REJECTED"}


class EncoreError(ValueError):
    pass


def now():
    return datetime.now(timezone.utc).isoformat()


def human(name, statement):
    if not isinstance(name, str) or not name.strip() or name.lower() in {"gpt", "carbon", "codex", "antigravity", "ai"}:
        raise EncoreError("a human operator must provide this instruction")
    if not isinstance(statement, str) or not statement.strip():
        raise EncoreError("the human's explicit instruction is required")
    return {"authorized_by": name, "statement": statement, "authorized_at": now()}


def move(project, target):
    current = project["state"]
    if current != target and target not in TRANSITIONS[current]:
        raise EncoreError(f"illegal project transition: {current} -> {target}")
    project["state"] = target


def inside(root, relative):
    root = Path(root).resolve()
    candidate = (root / relative).resolve()
    if not candidate.is_relative_to(root) or candidate == root:
        raise EncoreError(f"path must stay inside its project/workspace: {relative}")
    return candidate


def project_id(value):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{2,95}", value):
        raise EncoreError("invalid project ID")
    return value
