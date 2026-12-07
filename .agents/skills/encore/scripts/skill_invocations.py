"""Create and validate actual-attempt records; does not invoke a host or verify research."""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from skill_support import ROLES, STAGES, emit, load_json

STATES = {"SUCCEEDED_UNVERIFIED", "FAILED", "NOT_FOUND", "NEEDS_ACTIVATION", "INCOMPATIBLE", "CONFLICT", "SKIPPED"}
VERIFICATION = {"PENDING", "SUPPORTED", "CONTRADICTED", "UNRESOLVED", "NOT_APPLICABLE"}
REQUIRED = {"id", "skill_name", "agent", "platform", "invoked_at", "project_id", "stage", "purpose", "inputs", "outputs", "status", "success", "verification_status", "source", "invocation_method", "authorization_reference"}


def validate_record(record):
    if not isinstance(record, dict):
        return ["record must be an object"]
    errors = [f"missing {key}" for key in sorted(REQUIRED - record.keys())]
    for key in REQUIRED - {"inputs", "outputs", "success"}:
        if key in record and (not isinstance(record[key], str) or not record[key].strip()):
            errors.append(f"{key} must be a nonempty string")
    if ROLES.get(record.get("agent")) != record.get("platform"):
        errors.append("role/platform mismatch")
    if record.get("stage") not in STAGES:
        errors.append("invalid research workflow stage")
    if record.get("status") not in STATES:
        errors.append("invalid invocation status")
    if type(record.get("success")) is not bool:
        errors.append("success must be boolean")
    elif record["success"] != (record.get("status") == "SUCCEEDED_UNVERIFIED"):
        errors.append("success must describe actual execution, separate from verification")
    if record.get("verification_status") not in VERIFICATION:
        errors.append("invalid verification status")
    for key in ("inputs", "outputs"):
        if not isinstance(record.get(key), list):
            errors.append(f"{key} must be a list (use [] when absent)")
    if record.get("success") and not record.get("outputs"):
        errors.append("successful invocation requires output content or artifact locations")
    if not record.get("success") and not record.get("failure_reason"):
        errors.append("unsuccessful/skipped attempt requires failure_reason")
    if record.get("verification_status") in {"SUPPORTED", "CONTRADICTED", "UNRESOLVED"}:
        review = record.get("evidence_review", {})
        if not isinstance(review, dict):
            review = {}
        for key in ("reviewer", "reviewed_at", "method", "evidence_ids", "reference", "scope"):
            if not review.get(key):
                errors.append(f"Evidence review missing {key}")
    elif record.get("success") and record.get("verification_status") != "PENDING":
        errors.append("successful output awaits Evidence review")
    try:
        timestamp = datetime.fromisoformat(record.get("invoked_at", "").replace("Z", "+00:00"))
        if timestamp.tzinfo is None:
            errors.append("invoked_at requires timezone")
    except (ValueError, TypeError):
        errors.append("invalid invoked_at")
    return errors


def validate_records(records, expected_ids=()):
    errors, seen = [], set()
    for index, record in enumerate(records):
        identity = record.get("id") if isinstance(record, dict) else None
        if not isinstance(identity, str):
            identity = None
        if identity in seen:
            errors.append(f"duplicate invocation id: {identity}")
        seen.add(identity)
        errors.extend(f"record {index + 1} ({identity}): {error}" for error in validate_record(record))
    errors.extend(f"missing invocation record: {identity}" for identity in sorted(set(expected_ids) - seen))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    record_parser = sub.add_parser("record", help="validate then save a NEW per-attempt JSON file")
    record_parser.add_argument("--input", type=Path, required=True)
    record_parser.add_argument("--output", type=Path, required=True)
    validate_parser = sub.add_parser("validate", help="check records and expected attempt IDs in a supplied private index")
    validate_parser.add_argument("--index", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "record":
            record = load_json(args.input)
            errors = validate_record(record)
            if not errors:
                emit(record, args.output)
        else:
            index = load_json(args.index)
            records = [load_json(args.index.parent / name) for name in index.get("record_files", [])]
            errors = validate_records(records, index.get("expected_invocation_ids", []))
        if errors:
            emit({"valid": False, "errors": errors})
            return 1
        if args.command == "validate":
            emit({"valid": True, "record_count": len(records), "note": "Record validation only; no research result was verified."})
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"invocation record check failed: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
