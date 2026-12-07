"""Build a registry from observed metadata, with explicit per-platform annotations."""

from __future__ import annotations

import argparse
from pathlib import Path

from skill_support import PACKAGE, PLATFORMS, TRUST, emit, load_json, now

ANNOTATIONS = {"research_domains", "applicable_stages", "intended_capabilities", "category", "dependencies", "trust_status", "review_reference"}
AVAILABILITY = {"NOT_INSTALLED", "DISCOVERED_NEEDS_ACTIVATION", "AVAILABLE", "INCOMPATIBLE", "DISABLED"}


def generate(discovery, previous=None, confirmations=None):
    old = {s["id"]: s for s in (previous or {}).get("skills", [])}
    confirmations = (confirmations or {}).get("confirmations", [])
    skills = []
    for observed in discovery["skills"]:
        item = dict(observed)
        annotation = old.get(item["id"], {})
        # Descriptive curation survives rescan. Trust/availability must be renewed.
        for key in ANNOTATIONS - {"trust_status", "review_reference", "dependencies"}:
            if key in annotation:
                item[key] = annotation[key]
        for confirm in confirmations:
            if confirm.get("id") != item["id"]:
                continue
            platform = confirm.get("platform")
            if platform not in PLATFORMS or platform not in item["availability"]:
                raise ValueError("confirmation names an unobserved platform")
            state = confirm.get("availability")
            if state not in AVAILABILITY or not confirm.get("reference"):
                raise ValueError("confirmation requires availability and host evidence reference")
            if item["source"]["scope"] == "external" and state == "AVAILABLE":
                raise ValueError("external checkout is a candidate, not an installed host skill")
            item["availability"][platform] = state
            item.setdefault("host_confirmations", {})[platform] = confirm["reference"]
            if confirm.get("trust_status"):
                if confirm["trust_status"] not in TRUST or not confirm.get("review_reference"):
                    raise ValueError("trust requires a valid status and a basic review reference")
                item["trust_status"] = confirm["trust_status"]
                item["review_reference"] = confirm["review_reference"]
            if "dependencies" in confirm:
                item.setdefault("dependencies", {}).setdefault("by_platform", {})[platform] = confirm["dependencies"]
        skills.append(item)
    return {"encore_version": "0.4.1", "generated_at": now(), "skills": skills, "diagnostics": discovery.get("diagnostics", [])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--discovery", required=True, type=Path)
    parser.add_argument("--previous", type=Path, help="preserve descriptive curation, never stale trust")
    parser.add_argument("--confirmations", type=Path, help="current host visibility and basic review evidence")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        emit(generate(load_json(args.discovery), load_json(args.previous) if args.previous else None,
                      load_json(args.confirmations) if args.confirmations else None), args.output)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"registry generation failed: {exc}\n")


if __name__ == "__main__":
    main()
