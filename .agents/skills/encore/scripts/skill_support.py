"""Shared, standard-library-only helpers for ENCORE's local Skill tools."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
from datetime import datetime, timezone

PACKAGE = Path(__file__).resolve().parents[1]
PLATFORMS = {"codex", "antigravity"}
ROLES = {"GPT": "codex", "Carbon": "antigravity"}
STAGES = {
    "Independent Research": {"INDEPENDENT_RESEARCH"},
    "Cross Review": {"CROSS_REVIEW"},
    "Follow-up Research": {"FOLLOW_UP_RESEARCH"},
    "Research Synthesis": {"RESEARCH_SYNTHESIS"},
    "Human Review": {"HUMAN_REVIEW"},
    "Post-Decision": {"ADOPTED", "REJECTED"},
    "Joint Exploration": {"JOINT_EXPLORATION"},
}
TRUST = {"TRUSTED", "REVIEW_REQUIRED", "INCOMPATIBLE", "BLOCKED"}


def now():
    return datetime.now(timezone.utc).isoformat()


def load_json(path):
    """Our .yaml configuration uses JSON, a YAML subset, without PyYAML."""
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def emit(value, output=None):
    text = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    if output:
        # Reports are new artifacts. Never silently overwrite an existing one.
        with Path(output).open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
    else:
        print(text, end="")


def scalar(value):
    value = value.strip()
    if value.startswith('"'):
        # YAML double-quoted strings share the escapes used by these manifests.
        parsed, end = json.JSONDecoder().raw_decode(value)
        if value[end:].strip() and not value[end:].lstrip().startswith("#"):
            raise ValueError("unsupported quoted scalar suffix")
        return parsed
    if value.startswith("'"):
        match = re.fullmatch(r"'((?:[^']|'')*)'\s*(?:#.*)?", value)
        if not match:
            raise ValueError("invalid single-quoted scalar")
        return match[1].replace("''", "'")
    if value.startswith(("[", "{", "&", "*", "!")):
        raise ValueError("complex YAML scalar needs explicit review")
    return re.split(r"\s+#", value, maxsplit=1)[0].strip()


def frontmatter(text):
    """Extract routing scalars only; never interpret YAML tags or run code.

    Supports plain/quoted and folded/literal multiline scalars. Nested metadata
    is deliberately left alone. Unsupported forms remain visible as errors.
    """
    match = re.match(r"\A\ufeff?---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.S)
    if not match:
        raise ValueError("missing YAML frontmatter")
    lines = match[1].splitlines()
    result = {}
    for i, line in enumerate(lines):
        field = re.match(r"^([a-z][a-z0-9-]*):\s*(.*)$", line)
        if not field or field[1] not in {"name", "description", "compatibility", "license"}:
            continue
        key, value = field.groups()
        if key in result:
            raise ValueError(f"duplicate {key}")
        continuation = []
        for next_line in lines[i + 1:]:
            if next_line and not next_line[0].isspace():
                break
            continuation.append(next_line.strip())
        if re.fullmatch(r"[>|][+-]?", value):
            result[key] = (" " if value[0] == ">" else "\n").join(continuation).strip()
        else:
            # YAML permits continuation lines for plain and quoted scalars.
            joined = " ".join([value, *continuation]).strip()
            result[key] = scalar(joined)
    for key in ("name", "description"):
        if not isinstance(result.get(key), str) or not result[key].strip():
            raise ValueError(f"missing or invalid {key}")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", result["name"]) or len(result["name"]) > 64:
        raise ValueError("invalid skill name")
    if len(result["description"]) > 1024:
        raise ValueError("description exceeds 1024 characters")
    return result


def expand_path(value, base):
    path = Path(os.path.expandvars(os.path.expanduser(value)))
    return path.resolve() if path.is_absolute() else (Path(base) / path).resolve()


def context_errors(request):
    """Check supplied handoff metadata; this is not an OS access control."""
    if not isinstance(request, dict):
        return ["request must be an object"]
    required = ("project_id", "task", "problem", "purpose", "expected_output", "agent",
                "platform", "stage", "project_state", "authorization_reference")
    errors = [f"missing {key}" for key in required if not request.get(key)]
    agent, platform, stage = (request.get(k) for k in ("agent", "platform", "stage"))
    if ROLES.get(agent) != platform or platform not in PLATFORMS:
        errors.append("role/platform mismatch: GPT=codex, Carbon=antigravity")
    if request.get("platforms_available") is not True:
        errors.append("both platforms must be available; otherwise suspend research")
    if stage not in STAGES or request.get("project_state") not in STAGES.get(stage, set()):
        errors.append("stage/state mismatch or paused project")
    if stage == "Human Review" and not request.get("human_task_reference"):
        errors.append("Human Review requires a human-designated technical task")
    if stage == "Post-Decision" and (not request.get("human_decision_reference") or not request.get("human_task_reference")):
        errors.append("Post-Decision requires the human decision and authorized follow-up")
    authorized = request.get("authorized_inputs", [])
    if not isinstance(authorized, list) or not all(isinstance(p, str) for p in authorized):
        return errors + ["authorized_inputs must be a list of file paths"]
    allowed = {Path(p).resolve() for p in authorized}
    materials = request.get("inputs", [])
    if not isinstance(materials, list):
        return errors + ["inputs must be a list of handoff material records"]
    for material in materials:
        if not isinstance(material, dict):
            errors.append("input must identify path, owner and kind")
            continue
        path = material.get("path", "")
        if not isinstance(path, str) or not path or Path(path).resolve() not in allowed:
            errors.append(f"input outside authorized handoff: {path}")
        owner, kind = material.get("owner"), material.get("kind")
        if owner not in {"Carbon", "GPT", "human", "public", "joint"} or not kind:
            errors.append(f"input lacks provenance: {path}")
        if owner not in {agent, "human", "public"}:
            release = material.get("release", {})
            procedure_exception = material.get("procedure_exception", {})
            if not isinstance(release, dict) or not isinstance(procedure_exception, dict):
                errors.append(f"invalid release/procedure_exception metadata: {path}")
                continue
            procedure_exception_fields = {"rule", "reason", "scope", "authorized_by", "authorized_at", "independence_impact", "reliability_impact", "reference"}
            excepted = procedure_exception_fields <= procedure_exception.keys() and all(procedure_exception.get(k) for k in procedure_exception_fields)
            if not material.get("origin_stage"):
                errors.append(f"opponent/joint material requires origin_stage: {path}")
            if (kind == "review" or material.get("origin_stage") == "Cross Review") and not excepted:
                submissions = release.get("submissions", [])
                origin_round = material.get("round")
                valid = (origin_round and release.get("reference") and release.get("round") == origin_round
                         and isinstance(submissions, list) and all(isinstance(s, dict) for s in submissions)
                         and len(submissions) == 2
                         and {s.get("agent") for s in submissions} == {"Carbon", "GPT"}
                         and all(s.get("frozen") is True and s.get("submitted_at") and s.get("round") == origin_round for s in submissions))
                if not valid:
                    errors.append(f"opponent review content remains sealed: {path}")
            elif not release.get("reference") and not excepted:
                errors.append(f"opponent/joint material has no release or recorded procedure_exception: {path}")
    if stage == "Cross Review" and not request.get("round"):
        errors.append("Cross Review requires the current round")
    for field in ("capabilities", "research_domains"):
        value = request.get(field, [])
        if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            errors.append(f"{field} must be a list of strings")
    return errors
