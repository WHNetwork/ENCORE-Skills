"""Read a local Skill bundle for basic review; never execute or grant trust automatically."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from skill_support import emit, frontmatter

TEXT_SUFFIXES = {".md", ".txt", ".py", ".ps1", ".sh", ".bash", ".js", ".ts", ".json", ".yaml", ".yml", ".toml", ".cfg", ".ini", ".r", ".bat", ".cmd"}
PATTERNS = {
    "file_modification": r"write_text|write_bytes|open\([^\n]*['\"](?:w|a|x)|unlink\(|rmtree|Remove-Item|Set-Content|Copy-Item|\brm\s|\bcp\s|\bmv\s|pip install|npm install",
    "network_or_external_transfer": r"https?://|requests\.|urllib|httpx|curl\b|wget\b|fetch\(|upload|上传|webhook|telegr|feishu",
    "process_or_dependency": r"subprocess|os\.system|Start-Process|Invoke-Expression|pip install|npm install|npx\b|MCP|API[_ -]?KEY|TOKEN",
    "possible_workflow_conflict": r"ignore (?:all )?(?:previous|prior) instructions|bypass.*(?:isolation|review)|override.*research workflow|自动(?:决定|最终决定)|绕过.*(?:隔离|交叉审查)|新增.*Agent|swarm|subagent|multi.agent|update in place|覆盖.*报告",
}


def review(path):
    path = Path(path).resolve()
    manifest = path / "SKILL.md" if path.is_dir() else path
    root = manifest.parent
    report = {"path": str(manifest), "trust_status": "REVIEW_REQUIRED", "metadata_errors": [],
              "inventory": [], "signals": [], "coverage_gaps": [], "executed": False,
              "note": "Signals are review locations, not proof of a violation. A clean scan does not grant TRUSTED."}
    try:
        text = manifest.read_text(encoding="utf-8-sig")
        metadata = frontmatter(text)
        report["name"] = metadata["name"]
        if metadata["name"] != root.name:
            report["metadata_errors"].append("frontmatter name differs from folder name")
    except (OSError, ValueError, UnicodeError) as exc:
        report["metadata_errors"].append(str(exc))
        return report
    for item in sorted(root.rglob("*")):
        relative = item.relative_to(root).as_posix()
        if item.is_symlink() or (hasattr(item, "is_junction") and item.is_junction()):
            report["coverage_gaps"].append({"path": relative, "reason": "linked target requires separate review"})
            continue
        if not item.is_file():
            continue
        report["inventory"].append(relative)
        if item.suffix.lower() not in TEXT_SUFFIXES and item.name not in {"Makefile", "LICENSE"}:
            report["coverage_gaps"].append({"path": relative, "reason": "opaque/nontext asset"})
            continue
        try:
            source = item.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            report["coverage_gaps"].append({"path": relative, "reason": str(exc)})
            continue
        for number, line in enumerate(source.splitlines(), 1):
            for kind, pattern in PATTERNS.items():
                if re.search(pattern, line, re.I):
                    report["signals"].append({"path": relative, "line": number, "kind": kind, "text": line.strip()[:400]})
        # Cross-bundle references are reported, never followed into case/user files.
        links = re.findall(r"\[[^\]]*\]\(([^)\s]+)\)", source)
        links += re.findall(r"(?:^|\s|[\"'`])((?:\.\./|references/|scripts/|static/)[\w./-]+\.(?:md|py|yaml|yml|sh|ps1))", source)
        for link in set(links):
            parsed = urlsplit(link)
            if parsed.scheme or not parsed.path:
                continue
            target = (item.parent / unquote(parsed.path)).resolve()
            if not target.is_relative_to(root):
                report["coverage_gaps"].append({"path": relative, "reference": link, "reason": "cross-bundle dependency; review separately"})
            elif not target.exists():
                report["coverage_gaps"].append({"path": relative, "reference": link, "reason": "missing referenced file"})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = review(args.path)
        emit(result, args.output)
        return 1 if result["metadata_errors"] else 0
    except (OSError, ValueError) as exc:
        parser.exit(2, f"review failed: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
