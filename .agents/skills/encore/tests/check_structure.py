"""Read-only active package checks. Historical reports are preserved, not current contracts."""
import ast
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

import yaml

SKILL = Path(__file__).resolve().parents[1]
REPO = SKILL.parents[2]
errors = []


def check(ok, message):
    if not ok:
        errors.append(message)


def read(path):
    return path.read_text(encoding="utf-8")


def exact_file(path):
    current = Path(path.absolute().anchor)
    for part in path.absolute().parts[1:]:
        if part == "..":
            current = current.parent
        elif part != ".":
            if not current.is_dir() or part not in {p.name for p in current.iterdir()}:
                return False
            current /= part
    return current.is_file()


entry = read(SKILL / "SKILL.md")
fm = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", entry, re.S)
check(fm is not None, "missing frontmatter")
if fm:
    meta = yaml.safe_load(fm[1])
    check(isinstance(meta, dict), "frontmatter must be a mapping")
    if isinstance(meta, dict):
        check(set(meta) <= {"name", "description", "metadata", "license", "compatibility", "allowed-tools"}, "nonstandard frontmatter")
        check(meta.get("name") == "encore", "wrong skill name")
        d = meta.get("description", "")
        check(isinstance(d, str) and 0 < len(d) <= 1024 and not any(c in d for c in "<>"), "invalid description")
        extra = meta.get("metadata", {})
        check(isinstance(extra, dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in extra.items()), "metadata must map strings")
        check(extra.get("version") == "0.4.1", "wrong skill version")

active = [SKILL / "SKILL.md", *sorted((SKILL / "references").glob("*.md")),
          *sorted((SKILL / "templates").glob("*.md")), SKILL / "tests/rubric.md",
          *sorted((SKILL / "tests/test-cases").glob("*.md"))]
active += [REPO / n for n in ("README.md", "AGENTS.md", "TODO.md", "scripts/README.md")]
active += [p for p in sorted((REPO / "docs").glob("*.md")) if not p.name.startswith("v0.")]
report = REPO / "ENCORE_v0.4.1_Development_Report.md"
if report.exists():
    active.append(report)
links = 0
for p in active:
    text = read(p)
    check("\ufffd" not in text, f"{p}: invalid Unicode")
    for destination in re.findall(r"\[[^\]]*\]\(([^)\s]+)\)", text):
        parsed = urlsplit(destination.strip("<>"))
        if parsed.scheme or not parsed.path:
            continue
        links += 1
        check(exact_file(p.parent / unquote(parsed.path)), f"{p}: missing or case-mismatched link {destination}")
    if p != report:
        check(not re.search(r"\b(?:RJF|Investigation|Prosecution|Trial|Verdict|Court Dossier)\b|侦查|检察|庭审|卷宗|裁决", text),
              f"{p}: obsolete product terminology")

tree = ast.parse(read(REPO / "src/encore/core.py"))
transitions = None
for node in tree.body:
    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "TRANSITIONS" for t in node.targets):
        # Empty sets are calls, so gather keys directly without importing runtime.
        transitions = {ast.literal_eval(k) for k in node.value.keys}
states = set(re.findall(r"^\| `([A-Z_]+)` \|", read(SKILL / "references/architecture.md"), re.M))
check(states == transitions and len(states) == 12, "architecture/runtime state mismatch")

templates = {"research-brief", "independent-research-report", "cross-review-report", "follow-up-research-report",
             "joint-exploration-report", "research-synthesis-report", "human-decision-record",
             "procedure-exception-record", "skill-routing-report", "skill-invocation-record"}
check({p.stem for p in (SKILL / "templates").glob("*.md")} == templates, "unexpected/missing template")
for name in templates:
    p = SKILL / f"templates/{name}.md"
    if p.exists():
        fields = {}
        for line in read(p).splitlines():
            parts = [s.strip().strip("`") for s in line.strip("|").split("|")]
            if line.startswith("|") and len(parts) == 2:
                fields[parts[0]] = parts[1]
        check(fields.get("文档类型") == name, f"{name}: wrong type")
        check(fields.get("模板版本") == fields.get("ENCORE 版本") == "0.4.1", f"{name}: wrong version")

claims = set(re.findall(r"^\| `([A-Z][a-z]+)` \|", read(SKILL / "references/evidence.md"), re.M))
check(claims == {"Hypothesis", "Plausible", "Implemented", "Tested", "Reproduced", "Contradicted", "Unresolved"}, "Claim statuses differ")
registry = json.loads(read(SKILL / "config/skill-registry.yaml"))
ids = set()
required = {"name", "description", "source", "local_path", "supported_platforms", "research_domains",
            "applicable_stages", "intended_capabilities", "dependencies", "availability", "trust_status"}
for item in registry["skills"]:
    check(required <= item.keys(), f"registry: missing fields {item.get('id')}")
    check(item["id"] not in ids, "duplicate candidate ID")
    ids.add(item["id"])
    check(item["source"]["scope"] == "external" and item["local_path"] is None, "candidate falsely local")
    check(set(item["availability"].values()) == {"NOT_INSTALLED"}, "candidate falsely installed")
    check(item["trust_status"] == "REVIEW_REQUIRED", "candidate automatically trusted")
check(len(ids) == 43 and registry["encore_version"] == "0.4.1", "candidate inventory changed")
check(len(json.loads(read(SKILL / "config/skill-categories.yaml"))["categories"]) == 6, "capability categories changed")
json.loads(read(SKILL / "config/platform-sources.yaml"))

# Removed mechanisms must not remain executable. Test fixtures may name removed APIs to assert their absence.
for p in [*sorted((REPO / "src/encore").glob("*.py")), *sorted((SKILL / "scripts").glob("*.py"))]:
    check(not re.search(r"hashlib|\.digest\(|SHA.?256|checksums?\.json|INTEGRITY_MISMATCH|checkpoint|ManualHandoffAdapter|WAITING_MANUAL|HYBRID|manual_agents|manual_availability|def attest\(", read(p), re.I),
          f"{p}: removed mechanism remains")
if errors:
    raise SystemExit("FAIL\n" + "\n".join(errors))
print(f"PASS: frontmatter; {links} active relative links; {len(states)} runtime states; {len(templates)} templates; 7 Claim statuses; {len(ids)} external candidates; 6 categories; obsolete runtime mechanisms absent.")
print("Structure only. Mock and real platform behavior are separate validation scopes.")
