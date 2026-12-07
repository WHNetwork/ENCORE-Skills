"""RJF states and human decision contracts."""
from datetime import datetime, timezone
from pathlib import Path
import re

REPO = Path(__file__).resolve().parents[2]
SKILL = REPO / ".agents/skills/encore"
ROLES = {"Carbon": "antigravity", "GPT": "codex"}
TRANSITIONS = {
    "CREATED": {"PLATFORM_CHECK", "JOINT_EXPLORATION", "INVESTIGATION_COMPLETED"},
    "PLATFORM_CHECK": {"CREATED", "INVESTIGATION_IN_PROGRESS"},
    "INVESTIGATION_IN_PROGRESS": {"INVESTIGATION_COMPLETED"},
    "INVESTIGATION_COMPLETED": {"PROSECUTION_IN_PROGRESS", "PRE_TRIAL", "JOINT_EXPLORATION"},
    "PROSECUTION_IN_PROGRESS": {"PROSECUTION_PARTIALLY_SUBMITTED"},
    "PROSECUTION_PARTIALLY_SUBMITTED": {"PROSECUTION_SUBMITTED"},
    "PROSECUTION_SUBMITTED": {"PROSECUTION_UNSEALED"},
    "PROSECUTION_UNSEALED": {"SUPPLEMENTARY_INVESTIGATION", "JOINT_EXPLORATION", "PRE_TRIAL"},
    "SUPPLEMENTARY_INVESTIGATION": {"WAITING_FOR_HUMAN_DECISION", "PROSECUTION_IN_PROGRESS"},
    "WAITING_FOR_HUMAN_DECISION": {"SUPPLEMENTARY_INVESTIGATION", "JOINT_EXPLORATION", "PRE_TRIAL", "PROSECUTION_IN_PROGRESS"},
    "JOINT_EXPLORATION": {"WAITING_FOR_HUMAN_DECISION", "INVESTIGATION_COMPLETED"},
    "PRE_TRIAL": {"WAITING_FOR_DRAFTER", "READY_FOR_TRIAL", "SUPPLEMENTARY_INVESTIGATION", "JOINT_EXPLORATION"},
    "WAITING_FOR_DRAFTER": {"PRE_TRIAL", "SUPPLEMENTARY_INVESTIGATION"},
    "READY_FOR_TRIAL": {"TRIAL_IN_PROGRESS", "PRE_TRIAL", "SUPPLEMENTARY_INVESTIGATION"},
    "TRIAL_IN_PROGRESS": {"WAITING_FOR_HUMAN_VERDICT", "SUPPLEMENTARY_INVESTIGATION", "JOINT_EXPLORATION", "ADOPTED", "REJECTED", "DEFERRED"},
    "WAITING_FOR_HUMAN_VERDICT": {"TRIAL_IN_PROGRESS", "SUPPLEMENTARY_INVESTIGATION", "JOINT_EXPLORATION", "ADOPTED", "REJECTED", "DEFERRED"},
    "ADOPTED": {"ARCHIVED"}, "REJECTED": {"ARCHIVED"},
    "DEFERRED": {"SUPPLEMENTARY_INVESTIGATION", "PRE_TRIAL", "TRIAL_IN_PROGRESS", "ARCHIVED"},
    "SUSPENDED_PLATFORM_UNAVAILABLE": set(), "ARCHIVED": set(),
}
VERDICTS = {"ADOPT_CARBON": "ADOPTED", "ADOPT_GPT": "ADOPTED", "ADOPT_JOINT": "ADOPTED",
            "SUPPLEMENTARY_INVESTIGATION": "SUPPLEMENTARY_INVESTIGATION", "DEFER": "DEFERRED", "REJECT": "REJECTED"}
ALIASES = {"ADOPT-CARBON": "ADOPT_CARBON", "ADOPT-GPT": "ADOPT_GPT", "ADOPT-COMBINED": "ADOPT_JOINT",
           "SUPPLEMENT": "SUPPLEMENTARY_INVESTIGATION", "SUSPEND": "DEFER", "ASSIGN": "SUPPLEMENTARY_INVESTIGATION", "JOINT-EXPLORE": "SUPPLEMENTARY_INVESTIGATION"}


class EncoreError(ValueError):
    pass


def now():
    return datetime.now(timezone.utc).isoformat()


def human(name, statement):
    if not isinstance(name, str) or not name.strip() or name.lower() in {"gpt", "carbon", "codex", "antigravity", "ai"}:
        raise EncoreError("human operator name is required; an Agent cannot sign as the human")
    if not isinstance(statement, str) or not statement.strip():
        raise EncoreError("the human's explicit instruction/decision text is required")
    return {"authorized_by": name, "statement": statement, "authorized_at": now()}


def move(case, target):
    current = case["state"]
    if current == target:
        return
    if target == "SUSPENDED_PLATFORM_UNAVAILABLE" and current not in {"ADOPTED", "REJECTED", "ARCHIVED"}:
        case["suspension"] = {"state": current, "node": case.get("active_batch"), "at": now()}
    elif target not in TRANSITIONS[current]:
        raise EncoreError(f"illegal state transition: {current} -> {target}")
    case["state"] = target


def inside(root, relative):
    root = Path(root).resolve()
    candidate = (root / relative).resolve()
    if not candidate.is_relative_to(root) or candidate == root:
        raise EncoreError(f"path must stay inside the specified root: {relative}")
    return candidate


def case_id(value):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{2,95}", value):
        raise EncoreError("invalid case ID")
    return value
