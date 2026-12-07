"""Rank observed skills for a task and prepare a host-native handoff, without execution."""

from __future__ import annotations

import argparse
from pathlib import Path
import re

from skill_support import PACKAGE, context_errors, emit, load_json


def invocation_readiness(skill, request):
    platform = request["platform"]
    state = skill.get("availability", {}).get(platform, "INCOMPATIBLE")
    if state in {"INCOMPATIBLE", "DISABLED"}:
        return "INCOMPATIBLE", "not enabled for the current platform"
    if state == "NOT_INSTALLED":
        return "NOT_FOUND", "external candidate is not installed"
    if skill.get("trust_status") in {"BLOCKED", "INCOMPATIBLE"}:
        return "CONFLICT", f"trust status: {skill['trust_status']}"
    if state != "AVAILABLE":
        return "NEEDS_ACTIVATION", "confirm visibility in this host session"
    if skill.get("trust_status") != "TRUSTED" or not skill.get("review_reference"):
        return "REVIEW_REQUIRED", "inspect instructions, references and scripts first"
    dependencies = skill.get("dependencies", {})
    dependencies = dependencies.get("by_platform", {}).get(platform, dependencies)
    if dependencies.get("status") != "SATISFIED":
        return "FAILED", "dependencies not satisfied: " + str(dependencies.get("reason", dependencies.get("status", "UNKNOWN")))
    if request.get("permissions_confirmed") is not True:
        return "FAILED", "required host permissions have not been confirmed"
    if not Path(skill.get("local_path") or "__missing_skill__").is_file():
        return "NOT_FOUND", "registered SKILL.md no longer exists"
    return "READY", "host visibility, basic review, dependencies and permissions recorded"


def route(registry, request):
    errors = context_errors(request)
    if not isinstance(request, dict):
        return {"status": "BLOCKED_CONTEXT", "errors": errors, "selected_skill": None, "executed": False}
    base = {key: request.get(key) for key in ("project_id", "task", "agent", "platform", "stage", "problem", "purpose", "expected_output")}
    base.update({"selected_skill": None, "alternatives": [], "excluded": [], "errors": errors,
                 "executed": False, "fallback": "未调用外部 Skill；如使用 Agent 自身能力，另行记录实际操作。"})
    if errors:
        return {**base, "status": "BLOCKED_CONTEXT"}
    requested = set(request.get("capabilities", []))
    domains = set(request.get("research_domains", []))
    query_tokens = set(re.findall(r"[a-z0-9]{3,}|[\u4e00-\u9fff]{2,}", " ".join(str(request.get(k, "")) for k in ("task", "problem", "purpose")).lower()))
    candidates = []
    for skill in registry.get("skills", []):
        stages = skill.get("applicable_stages", [])
        if stages and request["stage"] not in stages:
            base["excluded"].append({"id": skill["id"], "reason": "outside applicable research workflow stages"})
            continue
        matches = requested & set(skill.get("intended_capabilities", []))
        text = " ".join([skill["name"], skill["description"]]).lower()
        words = sorted(token for token in query_tokens if token in text)
        if requested and not matches:
            continue
        if not requested and not words:
            continue
        status, reason = invocation_readiness(skill, request)
        entry = {"id": skill["id"], "name": skill["name"], "local_path": skill.get("local_path"),
                 "status": status, "reason": reason,
                 "selection_reason": {"matched_capabilities": sorted(matches), "matched_task_terms": words,
                                      "matched_domains": sorted(domains & set(skill.get("research_domains", [])))}}
        score = (len(matches), len(entry["selection_reason"]["matched_domains"]), len(words))
        candidates.append((status == "READY", score, entry))
    candidates.sort(key=lambda candidate: (not candidate[0], tuple(-x for x in candidate[1]), candidate[2]["id"]))
    ready = [entry for is_ready, _, entry in candidates if is_ready]
    base["alternatives"] = [entry for _, _, entry in candidates]
    if not ready:
        return {**base, "status": "NO_READY_SKILL"}
    selected = ready[0]
    base["alternatives"] = [e for e in base["alternatives"] if e["id"] != selected["id"]]
    base["selected_skill"] = selected
    method = f"在 Codex CLI/IDE 使用 ${selected['name']}，或在当前界面明确按名称请求；读取 {selected['local_path']} 并按需加载。" if request["platform"] == "codex" else f"在 Antigravity App/CLI 使用 /{selected['name']}，或明确按名称请求；读取 {selected['local_path']} 并按需加载。独立 IDE 以其实际可见菜单为准。"
    return {**base, "status": "READY", "host_handoff": method,
            "record_requirement": "实际尝试后使用 skill-invocation-record 模板与 skill_invocations.py 留痕；本报告不是调用成功记录。"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=PACKAGE / "config/skill-registry.yaml")
    parser.add_argument("--request", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = route(load_json(args.registry), load_json(args.request))
        emit(result, args.output)
        return 0 if result["status"] == "READY" else 1
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"routing failed: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
