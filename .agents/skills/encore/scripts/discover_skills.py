"""Read Skill metadata from configured roots; never activate or execute a Skill."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re

from skill_support import PACKAGE, PLATFORMS, emit, expand_path, frontmatter, load_json, now


def manifests(root):
    """Follow supported linked skill folders, stopping cycles and bundle descent."""
    if root.is_file():
        if root.name == "SKILL.md":
            yield root
        return
    pending, visited = [root], set()
    while pending:
        directory = pending.pop()
        resolved = directory.resolve()
        if resolved in visited:
            continue
        visited.add(resolved)
        if (directory / "SKILL.md").is_file():
            yield directory / "SKILL.md"
            continue
        for child in sorted(directory.iterdir(), reverse=True):
            if child.is_dir() and child.name not in {".git", "node_modules", "__pycache__", ".venv", "encore-cases"}:
                pending.append(child)


def inspect_manifest(path, source):
    path = Path(path)
    text = path.read_text(encoding="utf-8-sig")
    metadata = frontmatter(text)
    root = path.parent
    platforms = source.get("platforms", [])
    if not platforms or not set(platforms) <= PLATFORMS:
        raise ValueError("source platforms must name codex and/or antigravity")
    external = source.get("scope") == "external"
    declarations = []
    if metadata.get("compatibility"):
        declarations.append(metadata["compatibility"])
    for line in text.splitlines():
        if re.search(r"requires?\b|dependencies\b|依赖|前置|pip install|npm install|MCP", line, re.I):
            declarations.append(line.strip())
    for filename in ("requirements.txt", "pyproject.toml", "package.json", "environment.yml", "agents/openai.yaml", "manifest.yaml"):
        if (root / filename).is_file():
            declarations.append(f"inspect:{filename}")
    return {
        "id": f"{source['id']}:{path.resolve().as_posix()}",
        "name": metadata["name"], "description": metadata["description"],
        "source": {"id": source["id"], "scope": source.get("scope", "custom"), "url": source.get("url"), "surfaces": source.get("surfaces", [])},
        "local_path": str(path.resolve()), "supported_platforms": list(platforms),
        "research_domains": [], "applicable_stages": [], "intended_capabilities": [],
        "dependencies": {"declarations": list(dict.fromkeys(declarations)), "status": "UNKNOWN"},
        "availability": {p: "NOT_INSTALLED" if external else "DISCOVERED_NEEDS_ACTIVATION" for p in platforms},
        "trust_status": "REVIEW_REQUIRED", "has_references": (root / "references").is_dir(),
        "has_scripts": (root / "scripts").is_dir(),
        "has_templates": any((root / name).is_dir() for name in ("templates", "assets/templates", "resources/templates")),
        "discovery_notes": ["frontmatter name differs from directory; verify host selector"] if metadata["name"] != root.name else [],
    }


def discover(config, base, cwd=None):
    records, diagnostics = [], []
    sources = list(config.get("sources", []))
    if config.get("project_ancestors"):
        current = Path(cwd or Path.cwd()).resolve()
        for directory in (current, *current.parents):
            sources.append({"id": f"project:{directory.as_posix()}", "path": str(directory / ".agents/skills"), "scope": "project", "platforms": ["codex", "antigravity"]})
            sources.append({"id": f"antigravity-legacy-project:{directory.as_posix()}", "path": str(directory / ".agent/skills"), "scope": "project", "platforms": ["antigravity"]})
            if (directory / ".git").exists():
                break
    seen = set()
    for source in sources:
        try:
            if not source.get("id") or not source.get("path"):
                raise ValueError("source requires id and path")
            root = expand_path(source["path"], base)
            if not root.exists():
                diagnostics.append({"source": source["id"], "path": str(root), "status": "NOT_FOUND"})
                continue
            for path in manifests(root):
                key = (source["id"], str(path.resolve()))
                if key in seen:
                    continue
                seen.add(key)
                try:
                    records.append(inspect_manifest(path, source))
                except (OSError, ValueError, UnicodeError) as exc:
                    diagnostics.append({"source": source["id"], "path": str(path), "status": "INVALID_OR_UNREADABLE", "reason": str(exc)})
        except (OSError, ValueError) as exc:
            diagnostics.append({"source": source.get("id"), "status": "SCAN_FAILED", "reason": str(exc)})
    return {"encore_version": "0.4.0", "discovered_at": now(), "skills": records, "diagnostics": diagnostics}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, default=PACKAGE / "config/platform-sources.yaml")
    parser.add_argument("--root", action="append", default=[], help="additional read-only scan root")
    parser.add_argument("--platform", choices=sorted(PLATFORMS), help="platform for --root")
    parser.add_argument("--scope", choices=["project", "user", "external", "custom"], default="custom")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.root and not args.platform:
        parser.error("--root requires --platform; cross-platform availability is never assumed")
    try:
        config = load_json(args.sources)
        for index, root in enumerate(args.root):
            config.setdefault("sources", []).append({"id": f"extra-{index}", "path": str(Path(root).resolve()), "scope": args.scope, "platforms": [args.platform]})
        result = discover(config, args.sources.parent)
        emit(result, args.output)
        return 1 if any(d["status"] in {"SCAN_FAILED", "INVALID_OR_UNREADABLE"} for d in result["diagnostics"]) else 0
    except (OSError, ValueError) as exc:
        parser.exit(2, f"discovery failed: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
