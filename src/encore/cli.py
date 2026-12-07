"""Local two-platform research CLI. Native AI execution is explicitly opt-in."""
import argparse
import json
from pathlib import Path
import sys

from . import __version__
from .adapters import AntigravityAdapter, CodexAdapter
from .core import DECISIONS, EncoreError, ROLES
from .orchestrator import Orchestrator
from .skills import discover_local
from .storage import read_json, write_new


def output(value):
    print(json.dumps(value, ensure_ascii=False, indent=2))


def doctor():
    capabilities = {"GPT": CodexAdapter().detect(), "Carbon": AntigravityAdapter().detect()}
    return {"encore_version": __version__, "platforms": capabilities,
            "recommended_mode": "AUTOMATED" if all(v["programmatic"] for v in capabilities.values()) else "UNAVAILABLE",
            "note": "Installation and help probes only; authentication and real model execution are NOT_TESTED."}


def common(parser):
    parser.add_argument("--dry-run", action="store_true", default=argparse.SUPPRESS, help="preview without files or AI calls")
    parser.add_argument("--verbose", action="store_true", default=argparse.SUPPRESS)
    parser.add_argument("--projects-root", type=Path, default=argparse.SUPPRESS)


def human_options(parser):
    parser.add_argument("--human", help="actual human operator name")
    parser.add_argument("--statement", help="human's original instruction")


def execution_options(parser):
    parser.add_argument("--execute", action="store_true", help="confirm real AI calls and possible account usage")
    parser.add_argument("--timeout", type=float, default=900, help="per-process timeout in seconds")


def parser():
    top = argparse.ArgumentParser(prog="encore", description="ENCORE v0.4.1: two equal research Agents")
    top.add_argument("--version", action="version", version=__version__)
    top.add_argument("--projects-root", type=Path, default=Path("projects"))
    top.add_argument("--dry-run", action="store_true")
    top.add_argument("--verbose", action="store_true")
    sub = top.add_subparsers(dest="command", required=True)
    for name in ("doctor", "platforms"):
        p = sub.add_parser(name)
        common(p)
        p.add_argument("--output", type=Path)
    skills = sub.add_parser("skills")
    common(skills)
    skill_sub = skills.add_subparsers(dest="skill_command", required=True)
    p = skill_sub.add_parser("discover")
    common(p)
    p.add_argument("--sources", type=Path)
    p.add_argument("--output", type=Path)
    projects = sub.add_parser("project")
    common(projects)
    actions = projects.add_subparsers(dest="action", required=True)
    p = actions.add_parser("create")
    common(p)
    human_options(p)
    p.add_argument("--spec", required=True, type=Path)
    p.add_argument("--id")
    p.add_argument("--mock", action="store_true", help="synthetic simulation; no real AI")
    for action in ("status", "research", "review", "run", "release-reviews", "follow-up", "joint",
                   "prepare-summary", "human-review", "question", "decision", "pause", "resume",
                   "archive", "export", "override", "material"):
        p = actions.add_parser(action)
        common(p)
        p.add_argument("project_id")
        if action in {"research", "review", "run", "follow-up", "joint", "prepare-summary", "question"}:
            execution_options(p)
        if action in {"research", "review", "run"}:
            p.add_argument("--retry", action="store_true", help="human-confirmed retry of unfinished attempts")
        if action in {"review", "follow-up", "joint", "prepare-summary", "human-review", "question",
                      "decision", "pause", "resume", "archive", "export", "override"}:
            human_options(p)
        if action in {"run", "follow-up"}:
            p.add_argument("--agent", action="append", choices=list(ROLES))
        if action == "joint":
            p.add_argument("--mode", choices=["INDEPENDENT_THEN_JOINT", "DIRECT_JOINT"], default="INDEPENDENT_THEN_JOINT")
        if action == "prepare-summary":
            p.add_argument("--organizer", choices=list(ROLES))
        if action in {"question", "material"}:
            p.add_argument("--agent", required=True, choices=list(ROLES))
        if action == "decision":
            p.add_argument("--decision", required=True, choices=list(DECISIONS))
            p.add_argument("--reason", required=True)
        if action == "resume":
            p.add_argument("--confirm-stopped", action="append", default=[], metavar="TASK-ID")
        if action == "export":
            p.add_argument("--output", required=True, type=Path)
            p.add_argument("--agent", choices=list(ROLES), help="filtered role view; omit for human-held full archive")
        if action == "override":
            for flag in ("rule", "reason", "scope"):
                p.add_argument("--" + flag, required=True)
            p.add_argument("--independence-impact", default="See human instruction.")
            p.add_argument("--reliability-impact", default="Evidence still needs review.")
        if action == "material":
            p.add_argument("--path", required=True)
    return top


def main(argv=None):
    args = parser().parse_args(argv)
    if args.dry_run:
        output({"dry_run": True, "command": args.command, "action": getattr(args, "action", None),
                "project_id": getattr(args, "project_id", None), "projects_root": str(args.projects_root.resolve()),
                "real_ai_calls": False, "files_created": False,
                "note": "Preview only; execution validates current state and platform capabilities."})
        return 0
    try:
        if args.command in {"doctor", "platforms", "skills"}:
            result = discover_local(args.sources) if args.command == "skills" else doctor()
            if args.output:
                write_new(args.output, json.dumps(result, ensure_ascii=False, indent=2) + "\n")
        else:
            timeout = getattr(args, "timeout", 900)
            if timeout <= 0:
                raise EncoreError("timeout must be positive")
            app = Orchestrator(args.projects_root, timeout=timeout)
            action, identity = args.action, getattr(args, "project_id", None)
            name, statement = getattr(args, "human", None), getattr(args, "statement", None)
            if getattr(args, "execute", False):
                print("--execute confirms pending native AI calls; account usage may be incurred.", file=sys.stderr)
            if action == "create":
                spec = read_json(args.spec)
                base = args.spec.resolve().parent
                spec["materials"] = [str((base / path).resolve()) for path in spec.get("materials", [])]
                spec["registries"] = {agent: str((base / path).resolve()) for agent, path in spec.get("registries", {}).items()}
                result = app.create(spec, name, statement, args.id, args.mock)
            elif action == "status":
                result = app.status(identity)
            elif action in {"research", "review"}:
                extras = (name, statement) if action == "review" else ()
                result = getattr(app, action)(identity, args.execute, args.retry, *extras)
            elif action == "run":
                result = app.run(identity, args.execute, args.retry, args.agent)
            elif action == "release-reviews":
                result = app.release_reviews(identity)
            elif action == "follow-up":
                result = app.follow_up(identity, name, statement, args.agent, args.execute)
            elif action == "joint":
                result = app.joint(identity, name, statement, args.mode, args.execute)
            elif action == "prepare-summary":
                result = app.prepare_summary(identity, name, statement, args.organizer, args.execute)
            elif action == "human-review":
                result = app.human_review(identity, name, statement)
            elif action == "question":
                result = app.question(identity, args.agent, name, statement, args.execute)
            elif action == "decision":
                result = app.decision(identity, args.decision, args.reason, name, statement)
            elif action == "resume":
                result = app.resume(identity, name, statement, args.confirm_stopped)
            elif action == "export":
                result = app.export(identity, args.output, name, statement, args.agent)
            elif action == "override":
                result = app.override(identity, args.rule, args.reason, args.scope, name, statement,
                                      args.independence_impact, args.reliability_impact)
            elif action == "material":
                sys.stdout.buffer.write(app.material(identity, args.agent, args.path))
                return 0
            else:
                result = getattr(app, action)(identity, name, statement)
            if not args.verbose and isinstance(result, dict) and "tasks" in result:
                result = {key: result[key] for key in ("id", "state", "mode", "active_batch", "organizer", "execution_required", "message") if key in result} | {
                    "tasks": [{"id": t["task_id"], "agent": t["agent"], "stage": t["stage"],
                               "status": t["status"], "workspace": t.get("workspace")} for t in result["tasks"].values()]}
        output(result)
        return 0
    except (EncoreError, OSError, ValueError, KeyError, TypeError) as exc:
        output({"error": str(exc), "type": type(exc).__name__})
        return 2
    except KeyboardInterrupt:
        output({"error": "interrupted; inspect project status/resume before retry", "type": "KeyboardInterrupt"})
        return 130
