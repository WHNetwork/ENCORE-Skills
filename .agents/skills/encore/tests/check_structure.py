"""Read-only ENCORE package checks; these do not run agent behavior tests.

Run: python -X utf8 .agents/skills/encore/tests/check_structure.py
Requires PyYAML, also used by skill-creator's quick_validate.py.
"""

from pathlib import Path
import json
import re
from urllib.parse import unquote, urlsplit

import yaml


SKILL = Path(__file__).resolve().parents[1]
REPO = SKILL.parents[2]
STATES = {
    "CREATED", "INVESTIGATION_IN_PROGRESS", "INVESTIGATION_COMPLETED",
    "PROSECUTION_IN_PROGRESS", "PROSECUTION_SUBMITTED", "PROSECUTION_UNSEALED",
    "SUPPLEMENTARY_INVESTIGATION", "PRE_TRIAL", "WAITING_FOR_DRAFTER",
    "READY_FOR_TRIAL", "TRIAL_IN_PROGRESS", "WAITING_FOR_HUMAN_VERDICT",
    "SUSPENDED_PLATFORM_UNAVAILABLE", "ADOPTED", "REJECTED", "DEFERRED", "ARCHIVED",
    "PLATFORM_CHECK", "PROSECUTION_PARTIALLY_SUBMITTED", "WAITING_FOR_HUMAN_DECISION", "JOINT_EXPLORATION",
}
TEMPLATES = {
    "case-brief", "investigation-report", "prosecution-report",
    "supplementary-investigation-report", "court-dossier", "verdict",
    "waiver-record", "joint-exploration-report",
    "skill-routing-report", "skill-invocation-record",
}
VERDICTS = {
    "ADOPT-CARBON": "ADOPTED", "ADOPT-GPT": "ADOPTED",
    "ADOPT-COMBINED": "ADOPTED", "SUPPLEMENT": "SUPPLEMENTARY_INVESTIGATION",
    "ASSIGN": "SUPPLEMENTARY_INVESTIGATION", "JOINT-EXPLORE": "SUPPLEMENTARY_INVESTIGATION",
    "SUSPEND": "DEFERRED", "REJECT": "REJECTED",
}
ERRORS = []


def check(condition, message):
    if not condition:
        ERRORS.append(message)


def read(path):
    return path.read_text(encoding="utf-8")


def cells(line):
    return [part.strip().strip("`") for part in line.strip().strip("|").split("|")]


def exact_file(path):
    """Also catch case-only path errors on Windows before copying to Linux."""
    resolved = path.absolute()
    current = Path(resolved.anchor)
    for part in resolved.parts[1:]:
        if part == "..":
            current = current.parent
        elif part != ".":
            if not current.is_dir() or part not in {p.name for p in current.iterdir()}:
                return False
            current = current / part
    return current.is_file()


entry = read(SKILL / "SKILL.md")
frontmatter = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", entry, re.S)
check(frontmatter is not None, "SKILL.md: missing frontmatter")
if frontmatter:
    meta = yaml.safe_load(frontmatter.group(1))
    check(isinstance(meta, dict), "frontmatter must be a mapping")
    if isinstance(meta, dict):
        check(set(meta) <= {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}, "nonstandard frontmatter field")
        check(meta.get("name") == SKILL.name == "encore", "skill/folder name mismatch")
        description = meta.get("description", "")
        check(isinstance(description, str) and 0 < len(description) <= 1024 and not any(c in description for c in "<>"), "invalid description")
        extra = meta.get("metadata", {})
        check(isinstance(extra, dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in extra.items()), "metadata must map strings to strings")
        check(isinstance(extra, dict) and extra.get("version") == "0.4.0", "wrong metadata version")

markdown = sorted(SKILL.rglob("*.md"))
if (REPO / "docs/v0.2-development-report.md").is_file():
    markdown += [REPO / name for name in ("README.md", "AGENTS.md", "TODO.md", "CHANGELOG.md") if (REPO / name).is_file()]
    markdown += sorted((REPO / "docs").rglob("*.md"))
    markdown += sorted((REPO / "scripts").glob("*.md"))
    if (REPO / "ENCORE_v0.3_Development_Report.md").is_file():
        markdown.append(REPO / "ENCORE_v0.3_Development_Report.md")
    if (REPO / "ENCORE_v0.4_Development_Report.md").is_file():
        markdown.append(REPO / "ENCORE_v0.4_Development_Report.md")
link_count = 0
for path in markdown:
    source = read(path)
    check("\ufffd" not in source, f"{path}: Unicode replacement character")
    for destination in re.findall(r"\[[^\]]*\]\(([^)\s]+)\)", source):
        parsed = urlsplit(destination.strip("<>"))
        if parsed.scheme or not parsed.path:
            continue
        target = path.parent / unquote(parsed.path)
        link_count += 1
        check(exact_file(target), f"{path}: missing or case-mismatched link {destination}")

architecture = read(SKILL / "references/architecture.md")
state_rows = {}
for line in architecture.splitlines():
    if re.match(r"^\| `[A-Z_]+` \|", line):
        row = cells(line)
        check(len(row) == 6 and all(row), f"incomplete state row: {line}")
        check(row[0] not in state_rows, f"duplicate state: {row[0]}")
        state_rows[row[0]] = row
check(set(state_rows) == STATES, "state table differs from required 21 states")
for state, row in state_rows.items():
    targets = set(re.findall(r"`([A-Z_]+)`", row[-1]))
    check(targets <= STATES, f"{state}: unknown next states {targets - STATES}")

# Historical aliases are retained only in the explicit v0.1 continuation section.
legacy = r"\b(?:FILED|INVESTIGATING|SEALED|PROSECUTING|SUPPLEMENTARY|PRETRIAL|IN_TRIAL|REMANDED|SUSPENDED|DECIDED)\b"
current_docs = [SKILL / "SKILL.md", *sorted((SKILL / "references").glob("*.md")), *sorted((SKILL / "templates").glob("*.md")), *sorted((SKILL / "tests/test-cases").glob("*.md"))]
if (REPO / "docs/v0.2-development-report.md").is_file():
    current_docs += [REPO / "README.md", REPO / "docs/architecture.md", REPO / "docs/getting-started.md"]
for path in current_docs:
    source = read(path)
    if path.name == "architecture.md" and path.parent.name == "references":
        source = re.sub(r"### 2\.4 .*?(?=\n## 3\.)", "", source, flags=re.S)
    check(not re.search(legacy, source), f"{path}: obsolete case state outside history")
    references = set(re.findall(r"\b(?:INVESTIGATION|PROSECUTION|SUPPLEMENTARY|WAITING|TRIAL|SUSPENDED)_[A-Z_]+\b", source))
    check(references <= STATES, f"{path}: unknown case state {references - STATES}")

card_labels = {"输入", "执行职责", "输出", "调用条件", "与其他模块"}
card_count = 0
for name in ("architecture", "investigation", "prosecution", "trial", "evidence", "skill-routing"):
    source = read(SKILL / f"references/{name}.md")
    cards = re.split(r"^###? 模块卡\s*$", source, flags=re.M)[1:]
    for card in cards:
        card = re.split(r"^##? ", card, maxsplit=1, flags=re.M)[0]
        values = {r[0]: r[1] for line in card.splitlines() if line.startswith("|") and len(r := cells(line)) == 2}
        check(card_labels <= values.keys() and all(values.get(k) for k in card_labels), f"{name}: incomplete module card")
        card_count += 1
check(card_count == 7, f"expected seven module cards, found {card_count}")

for name in TEMPLATES:
    path = SKILL / f"templates/{name}.md"
    check(path.is_file(), f"missing template {name}")
    if path.is_file():
        fields = {r[0]: r[1] for line in read(path).splitlines() if line.startswith("|") and len(r := cells(line)) == 2}
        check(fields.get("文档类型") == name, f"{name}: wrong document type")
        check(fields.get("模板版本") == "0.4" and fields.get("ENCORE 版本") == "0.4.0", f"{name}: inconsistent version")

for name in ("references/trial.md", "templates/court-dossier.md"):
    mapping = {}
    for line in read(SKILL / name).splitlines():
        if line.startswith("|"):
            row = cells(line)
            if row[0] in VERDICTS:
                mapping[row[0]] = row[-1]
    check(set(mapping) == set(VERDICTS), f"{name}: missing verdict code")
    for code, state in VERDICTS.items():
        check(state in mapping.get(code, ""), f"{name}: {code} maps to wrong state")
options = set(re.findall(r"^- \[ \] ([A-Z-]+) ", read(SKILL / "templates/verdict.md"), re.M))
check(options == set(VERDICTS), "verdict template options differ")

claim_states = {"Hypothesis", "Plausible", "Implemented", "Tested", "Reproduced", "Contradicted", "Unresolved"}
evidence = read(SKILL / "references/evidence.md")
declared = set(re.findall(r"^\| `([A-Z][a-z]+)` \|", evidence, re.M))
check(declared == claim_states, "evidence status set differs")
tests = sorted((SKILL / "tests/test-cases").glob("TC-*.md"))
check({int(p.name[3:5]) for p in tests} == set(range(1, 16)), "expected TC-01 through TC-15")
index = read(SKILL / "tests/rubric.md")
check(all(f"test-cases/{p.name}" in index for p in tests), "test missing from rubric index")

# The checked-in registry is a sourced external inventory, never an install claim.
registry = json.loads(read(SKILL / "config/skill-registry.yaml"))
required = {"name", "description", "source", "local_path", "supported_platforms", "research_domains", "applicable_stages", "intended_capabilities", "dependencies", "availability", "trust_status"}
ids = set()
for item in registry["skills"]:
    check(required <= item.keys(), f"registry: missing fields for {item.get('name')}")
    check(item["id"] not in ids, f"registry: duplicate id {item['id']}")
    ids.add(item["id"])
    check(item["source"]["scope"] == "external" and item["local_path"] is None, "candidate falsely registered as local")
    check(set(item["availability"].values()) == {"NOT_INSTALLED"}, "candidate falsely marked installed")
    check(item["trust_status"] == "REVIEW_REQUIRED", "candidate automatically trusted")
categories = json.loads(read(SKILL / "config/skill-categories.yaml"))
check(len(categories["categories"]) == 6, "expected six research capability categories")
json.loads(read(SKILL / "config/platform-sources.yaml"))

if ERRORS:
    raise SystemExit("FAIL\n" + "\n".join(ERRORS))
print(f"PASS: frontmatter; {link_count} relative links; {len(STATES)} states; 7 module cards; {len(TEMPLATES)} templates; 8 verdict mappings; 7 Claim statuses; 15 case definitions; {len(ids)} external candidates; 6 capability categories.")
print(f"SKILL.md: {len(entry.splitlines())} lines / {len(entry.encode('utf-8'))} bytes. Structure only; no platform behavior was executed.")
