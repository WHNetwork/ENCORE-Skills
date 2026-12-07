"""Repository CLI. Real AI work is opt-in; tests use MockAdapter."""
import argparse
import json
from pathlib import Path
import sys

from . import __version__
from .adapters import AntigravityAdapter, CodexAdapter
from .core import EncoreError, ROLES
from .orchestrator import Orchestrator
from .skills import discover_local
from .storage import read_json, write_new


def output(value):
    print(json.dumps(value, ensure_ascii=False, indent=2))


def doctor():
    capabilities = {"GPT": CodexAdapter().detect(), "Carbon": AntigravityAdapter().detect()}
    return {"encore_version": __version__, "platforms": capabilities,
            "recommended_mode": "AUTOMATED" if all(v["programmatic"] for v in capabilities.values()) else "HYBRID",
            "note": "Help probes only; authentication and real Agent execution were not tested. Manual channels require explicit availability attestations."}


def common(parser):
    parser.add_argument("--dry-run", action="store_true", default=argparse.SUPPRESS, help="preview only; do not create files or call Agents")
    parser.add_argument("--verbose", action="store_true", default=argparse.SUPPRESS)
    parser.add_argument("--cases-root", type=Path, default=argparse.SUPPRESS, help="local case archive root")


def human_options(parser):
    parser.add_argument("--human", help="actual human operator name (cannot be GPT/Carbon)")
    parser.add_argument("--statement", help="human's original instruction/confirmation")


def execution_options(parser):
    parser.add_argument("--execute", action="store_true", help="confirm the listed real Agent calls; may incur account usage")
    parser.add_argument("--retry", action="store_true", help="retry only failed/interrupted tasks, keeping earlier attempts")
    parser.add_argument("--timeout", type=float, default=900, help="per-attempt process timeout in seconds")


def parser():
    top = argparse.ArgumentParser(prog="encore", description="ENCORE v0.4: local two-platform RJF execution")
    top.add_argument("--version", action="version", version=__version__)
    top.add_argument("--cases-root", type=Path, default=Path("encore-cases"))
    top.add_argument("--dry-run", action="store_true")
    top.add_argument("--verbose", action="store_true")
    sub = top.add_subparsers(dest="command", required=True)
    for name in ("doctor", "platforms"):
        p = sub.add_parser(name)
        common(p)
        p.add_argument("--output", type=Path)
    skills = sub.add_parser("skills")
    skill_sub = skills.add_subparsers(dest="skill_command", required=True)
    p = skill_sub.add_parser("discover")
    common(p)
    p.add_argument("--sources", type=Path)
    p.add_argument("--output", type=Path)
    cases = sub.add_parser("case")
    case_sub = cases.add_subparsers(dest="action", required=True)
    p = case_sub.add_parser("create")
    common(p)
    human_options(p)
    p.add_argument("--spec", required=True, type=Path)
    p.add_argument("--id")
    p.add_argument("--mock", action="store_true", help="synthetic simulation; no real AI")
    p.add_argument("--manual-agent", choices=list(ROLES), action="append", default=[])
    actions = ["status", "investigate", "prosecute", "run", "submit", "unseal", "supplement", "joint", "prepare-trial", "trial", "question", "verdict", "pause", "resume", "archive", "export", "attest-platform", "waive", "material"]
    for action in actions:
        p = case_sub.add_parser(action)
        common(p)
        p.add_argument("case_id")
        if action in {"investigate", "prosecute", "run", "supplement", "joint", "prepare-trial", "question"}:
            execution_options(p)
        if action in {"prosecute", "submit", "supplement", "joint", "prepare-trial", "trial", "question", "verdict", "pause", "resume", "archive", "export", "attest-platform", "waive"}:
            human_options(p)
        if action in {"run", "supplement"}:
            p.add_argument("--agent", action="append", choices=list(ROLES))
        if action == "submit":
            p.add_argument("--task", required=True)
            p.add_argument("--result", required=True, type=Path)
        if action == "supplement":
            p.add_argument("--no-peer-review", action="store_true")
        if action == "joint":
            p.add_argument("--mode", choices=["INDEPENDENT_THEN_JOINT", "DIRECT_JOINT"], default="INDEPENDENT_THEN_JOINT")
        if action == "prepare-trial":
            p.add_argument("--drafter", choices=["carbon", "gpt", "Carbon", "GPT"])
        if action in {"question", "attest-platform", "material"}:
            p.add_argument("--agent", required=True, choices=list(ROLES))
        if action == "verdict":
            p.add_argument("--decision", required=True)
            p.add_argument("--reason", required=True)
        if action == "resume":
            p.add_argument("--confirm-stopped", action="append", default=[], metavar="TASK-ID")
        if action == "export":
            p.add_argument("--output", required=True, type=Path)
            p.add_argument("--agent", choices=list(ROLES), help="filtered role view; omit only for human-held full archive")
        if action == "attest-platform":
            p.add_argument("--unavailable", action="store_true")
        if action == "waive":
            p.add_argument("--rule", required=True)
            p.add_argument("--reason", required=True)
            p.add_argument("--scope", required=True)
        if action == "material":
            p.add_argument("--path", required=True)
    return top


def main(argv=None):
    args = parser().parse_args(argv)
    if args.dry_run:
        output({"dry_run": True, "command": args.command, "action": getattr(args, "action", None),
                "case_id": getattr(args, "case_id", None), "cases_root": str(args.cases_root.resolve()),
                "real_ai_calls": False, "files_created": False, "note": "Plan preview only; execution will validate current state and platform availability."})
        return 0
    try:
        if args.command in {"doctor", "platforms"}:
            result = doctor()
            if args.output:
                write_new(args.output, json.dumps(result, ensure_ascii=False, indent=2) + "\n")
        elif args.command == "skills":
            result = discover_local(args.sources)
            if args.output:
                write_new(args.output, json.dumps(result, ensure_ascii=False, indent=2) + "\n")
        else:
            timeout = getattr(args, "timeout", 900)
            if timeout <= 0:
                raise EncoreError("timeout must be positive")
            app = Orchestrator(args.cases_root, timeout=timeout)
            action = args.action
            if getattr(args, "execute", False):
                print("Execution confirmed by --execute: pending tasks only, Carbon=Antigravity and GPT=Codex; account usage may be incurred. Timeout: " + str(timeout) + "s.", file=sys.stderr)
            name, statement = getattr(args, "human", None), getattr(args, "statement", None)
            identity = getattr(args, "case_id", None)
            if action == "create":
                spec = read_json(args.spec)
                base = args.spec.resolve().parent
                spec["materials"] = [str((base / path).resolve()) for path in spec.get("materials", [])]
                spec["registries"] = {agent: str((base / path).resolve()) for agent, path in spec.get("registries", {}).items()}
                result = app.create(spec, name, statement, args.id, args.mock, args.manual_agent)
            elif action == "status":
                result = app.status(identity)
            elif action == "investigate":
                result = app.investigate(identity, args.execute, args.retry)
            elif action == "prosecute":
                result = app.prosecute(identity, args.execute, args.retry, name, statement)
            elif action == "run":
                result = app.run(identity, args.execute, args.retry, args.agent)
            elif action == "submit":
                result = app.submit(identity, args.task, args.result, name, statement)
            elif action == "unseal":
                result = app.unseal(identity)
            elif action == "supplement":
                result = app.supplement(identity, name, statement, args.agent, args.execute, args.no_peer_review)
            elif action == "joint":
                result = app.joint(identity, name, statement, args.mode, args.execute)
            elif action == "prepare-trial":
                drafter = {"carbon": "Carbon", "gpt": "GPT"}.get(args.drafter, args.drafter)
                result = app.prepare_trial(identity, name, statement, drafter, args.execute)
            elif action == "trial":
                result = app.trial(identity, name, statement)
            elif action == "question":
                result = app.question(identity, args.agent, name, statement, args.execute)
            elif action == "verdict":
                result = app.verdict(identity, args.decision, args.reason, name, statement)
            elif action == "pause":
                result = app.pause(identity, name, statement)
            elif action == "resume":
                result = app.resume(identity, name, statement, args.confirm_stopped)
            elif action == "archive":
                result = app.archive(identity, name, statement)
            elif action == "export":
                result = app.export(identity, args.output, name, statement, args.agent)
            elif action == "attest-platform":
                result = app.attest(identity, args.agent, name, statement, not args.unavailable)
            elif action == "waive":
                result = app.waive(identity, args.rule, args.reason, args.scope, name, statement)
            else:
                data = app.material(identity, args.agent, args.path)
                sys.stdout.buffer.write(data)
                return 0
            if not args.verbose and isinstance(result, dict) and "tasks" in result:
                result = {key: result[key] for key in ("id", "state", "execution_mode", "active_batch", "drafter") if key in result} | {"tasks": [{"id": t["task_id"], "agent": t["agent"], "stage": t["stage"], "status": t["status"], "workspace": t.get("workspace")} for t in result["tasks"].values()]}
        output(result)
        return 0
    except (EncoreError, OSError, ValueError, KeyError) as exc:
        output({"error": str(exc), "type": type(exc).__name__})
        return 2
    except KeyboardInterrupt:
        output({"error": "interrupted; use case status/resume before retry", "type": "KeyboardInterrupt"})
        return 130
