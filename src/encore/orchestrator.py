"""Local, resumable two-role RJF execution. All research is done by the two hosts."""
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import shutil
from uuid import uuid4
from zipfile import ZipFile, ZIP_DEFLATED

from .adapters import AntigravityAdapter, CodexAdapter, ManualHandoffAdapter, MockAdapter, NativeAdapter, RESULT_SCHEMA, validate_result
from .core import ALIASES, EncoreError, ROLES, SKILL, VERDICTS, human, inside, move, now
from .storage import CaseStore, atomic_json, digest, read_json, write_new
from .skills import route_task, validate_record

DOCUMENTS = {"Investigation": "investigation-report", "Prosecution": "prosecution-report",
             "Supplementary Investigation": "supplementary-investigation-report", "Joint": "joint-exploration-report",
             "Pre-Trial": "court-dossier", "Trial": "supplementary-investigation-report"}


class Orchestrator:
    def __init__(self, root="encore-cases", adapters=None, timeout=900):
        self.store = CaseStore(root)
        self.adapters = adapters
        self.timeout = timeout

    def _save(self, directory, case, event, details=None):
        saved = self.store.commit(directory, case, event, details)
        case["sequence"], case["updated_at"] = saved["sequence"], saved["updated_at"]
        atomic_json(directory / "manifests/checksums.json", case["files"])
        atomic_json(directory / "evidence/registry.json", {"entries": case["evidence"], "note": "PENDING scientific review; no automatic Claim upgrade"})

    def _track(self, directory, case, path):
        case["files"][Path(path).relative_to(directory).as_posix()] = digest(path)

    @staticmethod
    def _document(kind, case, record):
        template = (SKILL / "templates" / f"{kind}.md").read_text(encoding="utf-8")
        template = template.replace("ENC-YYYYMMDD-slug", case["id"])
        return template + "\n\n## Actual recorded data / 实际程序记录\n\n```json\n" + json.dumps(record, ensure_ascii=False, indent=2) + "\n```\n"

    def _verify(self, directory, case):
        changed = [path for path, checksum in case["files"].items()
                   if not inside(directory, path).is_file() or digest(inside(directory, path)) != checksum]
        if changed:
            self._save(directory, case, "INTEGRITY_MISMATCH", {"paths": changed})
            raise EncoreError("frozen material changed or disappeared: " + ", ".join(changed))

    def _authorization(self, directory, case, name, statement, action):
        record = {**human(name, statement), "action": action, "id": f"HU-{len(case['authorizations']) + 1:04d}"}
        case["authorizations"].append(record)
        self._save(directory, case, "HUMAN_AUTHORIZATION", {"id": record["id"], "action": action, "human": name})
        return record["id"]

    def create(self, spec, operator, statement, identity=None, mock=False, manual_agents=()):
        if not isinstance(spec, dict) or not spec.get("question") or not spec.get("goal"):
            raise EncoreError("case specification requires question and goal")
        if spec.get("research_mode", "STANDARD") not in {"STANDARD", "DEEP", "OPEN_RESEARCH"}:
            raise EncoreError("research_mode must be STANDARD, DEEP or OPEN_RESEARCH")
        human(operator, statement)
        identity = identity or f"CASE-{datetime.now().strftime('%Y%m%d')}-{uuid4().hex[:8]}"
        with self.store.lock(identity, create=True) as directory:
            case = {"id": identity, "encore_version": "0.4.0", "state": "CREATED", "created_at": now(),
                    "spec": deepcopy(spec), "execution_mode": "MOCK" if mock else "HYBRID", "manual_agents": list(manual_agents),
                    "manual_availability": {}, "files": {}, "tasks": {}, "reports": [], "batches": [], "active_batch": None,
                    "authorizations": [], "waivers": [], "evidence": [], "runtime_metadata": [], "drafter": None,
                    "supplement_round": 0, "prosecution_round": 0, "joint_round": 0, "verdicts": []}
            baseline = []
            for index, source in enumerate(spec.get("materials", []), 1):
                source = Path(source).resolve()
                if not source.is_file():
                    raise EncoreError(f"baseline material is not a regular file: {source}")
                target = directory / "shared/baseline-materials" / f"{index:03d}-{source.name}"
                write_new(target, source.read_bytes())
                self._track(directory, case, target)
                baseline.append(target.relative_to(directory).as_posix())
            case["baseline"] = baseline
            brief = self._document("case-brief", case, {"human_confirmation": human(operator, statement), "specification": {k: v for k, v in spec.items() if k not in {"registries", "materials"}}})
            write_new(directory / "shared/case-brief.md", brief)
            self._track(directory, case, directory / "shared/case-brief.md")
            for agent in ROLES:
                registry = spec.get("registries", {}).get(agent)
                if registry:
                    path = directory / agent.lower() / "skill-registry.json"
                    write_new(path, Path(registry).read_bytes())
                    self._track(directory, case, path)
            self._save(directory, case, "CASE_CREATED", {"synthetic": mock, "roles": ROLES})
            self._authorization(directory, case, operator, statement, "create-and-authorize-initial-investigation")
            return deepcopy(case)

    def _adapters(self, case):
        if self.adapters is not None:
            if set(self.adapters) != set(ROLES) or any(self.adapters[agent].agent != agent or self.adapters[agent].platform != ROLES[agent] for agent in ROLES):
                raise EncoreError("adapter identity does not match its fixed platform role")
            return self.adapters
        if case["execution_mode"] == "MOCK":
            return {agent: MockAdapter(agent) for agent in ROLES}
        native = {"Carbon": AntigravityAdapter(), "GPT": CodexAdapter()}
        selected = {}
        for agent, adapter in native.items():
            if agent in case["manual_agents"] or not adapter.detect()["programmatic"]:
                selected[agent] = ManualHandoffAdapter(agent, case["manual_availability"].get(agent))
            else:
                selected[agent] = adapter
        return selected

    def _platforms(self, directory, case):
        adapters = self._adapters(case)
        capabilities = {agent: adapters[agent].capability_check() for agent in ROLES}
        if not all(value["available"] for value in capabilities.values()):
            if case["state"] != "SUSPENDED_PLATFORM_UNAVAILABLE":
                move(case, "SUSPENDED_PLATFORM_UNAVAILABLE")
            self._save(directory, case, "CASE_SUSPENDED", {"unavailable": [agent for agent, value in capabilities.items() if not value["available"]]})
            return None
        case["execution_mode"] = "MOCK" if all(isinstance(a, MockAdapter) for a in adapters.values()) else "AUTOMATED" if all(c["programmatic"] for c in capabilities.values()) else "HYBRID"
        self._save(directory, case, "PLATFORM_CHECKED", {"mode": case["execution_mode"], "capabilities": {a: {k: v for k, v in c.items() if k not in {"help", "probe_stderr", "availability_basis"}} for a, c in capabilities.items()}})
        return adapters

    def status(self, identity):
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            self._verify(directory, case)
            return deepcopy(case)

    def attest(self, identity, agent, operator, statement, available=True):
        if agent not in ROLES:
            raise EncoreError("unknown role")
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            reference = self._authorization(directory, case, operator, statement, "manual-platform-availability")
            case["manual_availability"][agent] = {"reference": reference, "platform": ROLES[agent], "at": now()} if available else None
            self._save(directory, case, "MANUAL_PLATFORM_ATTESTED", {"agent": agent, "available": available})
            return deepcopy(case)

    def _new_batch(self, directory, case, stage, agents, purpose, authorization, origin=None):
        batch_id = f"B{len(case['batches']) + 1:04d}"
        round_number = case["prosecution_round"] if stage == "Prosecution" else case["supplement_round"] if stage == "Supplementary Investigation" else case["joint_round"] if stage == "Joint" else 1
        batch = {"id": batch_id, "stage": stage, "round": round_number, "tasks": [], "origin": origin, "complete": False}
        for agent in agents:
            task_id = f"{batch_id}-{agent}"
            task = {"task_id": task_id, "case_id": case["id"], "batch_id": batch_id, "agent": agent, "platform": ROLES[agent],
                    "stage": stage, "round": round_number, "document_type": DOCUMENTS[stage], "purpose": purpose,
                    "status": "PLANNED", "attempts": 0, "authorization_reference": authorization,
                    "capabilities": case["spec"].get("capabilities", {}).get(agent, [])}
            case["tasks"][task_id] = task
            batch["tasks"].append(task_id)
        case["batches"].append(batch)
        case["active_batch"] = batch_id
        self._save(directory, case, "TASKS_PLANNED", {"batch": batch_id, "stage": stage, "tasks": batch["tasks"]})
        return batch

    def _batch(self, case):
        return next((b for b in case["batches"] if b["id"] == case["active_batch"]), None)

    def _inputs(self, directory, case, task):
        rows = [{"source": p, "owner": "human", "kind": "baseline", "origin_stage": "Investigation"} for p in ["shared/case-brief.md", *case["baseline"]]]
        for report in case["reports"]:
            own = report["agent"] == task["agent"]
            shared_joint = task["stage"] == "Joint" and report["batch_id"] == task["batch_id"]
            assigned_review = task.get("peer_review") and report["batch_id"] == task["batch_id"]
            if not (report.get("released") or own or shared_joint or assigned_review):
                continue
            if task["stage"] == "Investigation":
                continue  # same baseline only, even when a first result already exists
            if task["stage"] == "Prosecution" and report["stage"] == "Prosecution" and report["round"] == task["round"]:
                continue  # including own frozen opinion; no current-round cross context
            for path in [report["path"], *report["artifacts"]]:
                row = {"source": path, "owner": report["agent"], "kind": "prosecution" if report["stage"] == "Prosecution" else "report-or-artifact",
                       "origin_stage": report["stage"], "round": report["round"], "release": {"reference": report.get("release_reference", "authorized-joint-or-peer-review")}}
                if report["stage"] == "Prosecution":
                    row["release"].update({"round": report["round"], "submissions": [{"agent": r["agent"], "round": r["round"], "frozen": True, "submitted_at": r["submitted_at"]} for r in case["reports"] if r["stage"] == "Prosecution" and r["round"] == report["round"]]})
                rows.append(row)
        if task["stage"] in {"Pre-Trial", "Trial"}:
            for waiver in case["waivers"]:
                rows.append({"source": waiver["path"], "owner": "human", "kind": "waiver", "origin_stage": "Pre-Trial"})
            rows.append({"source": "evidence/registry.json", "owner": "human", "kind": "evidence-index", "origin_stage": "Pre-Trial"})
            if task["stage"] == "Trial" and case.get("dossier"):
                rows.append({"source": case["dossier"], "owner": "human", "kind": "released-court-dossier", "origin_stage": "Pre-Trial"})
        return rows

    def _prepare(self, directory, case, task):
        self._verify(directory, case)
        task["attempts"] += 1
        relative = f"{task['agent'].lower()}/workspace/{task['task_id']}/attempt-{task['attempts']:03d}"
        workspace = inside(directory, relative)
        workspace.mkdir(parents=True, exist_ok=False)
        task["workspace"] = relative
        task["status"] = "PREPARING"
        self._save(directory, case, "ATTEMPT_PREPARING", {"task": task["task_id"], "attempt": task["attempts"]})
        inputs = []
        for index, row in enumerate(self._inputs(directory, case, task)):
            target = workspace / "inputs" / f"{index:03d}-{Path(row['source']).name}"
            write_new(target, inside(directory, row["source"]).read_bytes())
            inputs.append({**row, "path": str(target.resolve()), "sha256": digest(target)})
        task["input_manifest"] = [{**row, "path": Path(row["path"]).relative_to(workspace).as_posix()} for row in inputs]
        registry_path = directory / task["agent"].lower() / "skill-registry.json"
        registry = read_json(registry_path) if registry_path.exists() else read_json(SKILL / "config/skill-registry.yaml")
        routed = route_task(registry, task, case, inputs)
        task["skill_route"] = routed
        if task["stage"] in {"Pre-Trial", "Trial"}:
            task["procedure_summary"] = {"authorizations": case["authorizations"], "waivers": case["waivers"],
                                         "report_index": [{k: r[k] for k in ("path", "agent", "stage", "round", "submitted_at", "released")} for r in case["reports"]],
                                         "events": [{k: e[k] for k in ("time", "type", "state", "details")} for e in self.store.events(directory) if e["type"] in {"CASE_SUSPENDED", "CASE_RESUMED", "CASE_PAUSED_BY_HUMAN", "PROCEDURE_WAIVED", "REPORTS_UNSEALED", "TASK_FAILED"}],
                                         "isolation": "PROCEDURAL; no verified OS read containment"}
        write_new(workspace / "skill-routing.json", json.dumps(routed, ensure_ascii=False, indent=2))
        shutil.copytree(SKILL, workspace / ".agents/skills/encore", ignore=shutil.ignore_patterns("__pycache__", "tests"))
        template = (SKILL / "templates" / f"{task['document_type']}.md").read_text(encoding="utf-8")
        prompt = (f"# ENCORE task {task['task_id']}\nCase: {case['id']}\nYou are {task['agent']} on {task['platform']}.\n"
                  f"Stage: {task['stage']}; round: {task['round']}; purpose: {task['purpose']}\n"
                  "Use the local ENCORE skill and supplied template. Read case data only from inputs listed in task.json and your own workspace. "
                  "You may inspect this host's enabled Skill metadata; load only actually available, reviewed specialist bundles and their reviewed dependencies within the task authorization. "
                  "Do not search parent directories, other role workspaces, case state/checkpoints, external private projects, or sealed opinions. "
                  "This is procedural isolation; do not claim OS read containment. No extra Agent, no human verdict, no global installs or git push. "
                  "Keep counterevidence and uncertainty. Do not run unknown external Skill scripts. "
                  "Use only actually available platform skills, keep every actual attempt record, including failures/skips. "
                  "Successful output remains pending Evidence review. If routing selected a skill, supply its actual invocation or skipped record.\n"
                  + ("JOINT_EXPLORATION: identify actual contributions and remaining disagreements; no claim of independent replication.\n" if task["stage"] == "Joint" else "")
                  + f"Return ONLY one JSON object matching result-schema.json. IDs and identity must match task.json. Report Markdown is the report field, not an automatically signed human decision.\n\n{template}\n")
        write_new(workspace / "task.md", prompt)
        write_new(workspace / "task.json", json.dumps({k: v for k, v in task.items() if k not in {"skill_route", "workspace"}}, ensure_ascii=False, indent=2))
        write_new(workspace / "result-schema.json", json.dumps(RESULT_SCHEMA, ensure_ascii=False, indent=2))
        return workspace, prompt

    def _accept(self, directory, case, task, result, result_root):
        if task["status"] == "SUBMITTED":
            raise EncoreError("task already formally submitted; original report will not be overwritten")
        validate_result(task, result, result_root)
        workspace = inside(directory, task["workspace"])
        changed_inputs = [row["path"] for row in task["input_manifest"] if not inside(workspace, row["path"]).is_file() or digest(inside(workspace, row["path"])) != row["sha256"]]
        if changed_inputs:
            self._save(directory, case, "INPUT_SNAPSHOT_MISMATCH", {"task": task["task_id"], "paths": changed_inputs})
            raise EncoreError("task input snapshot changed; report was not accepted")
        invocation_records = []
        seen_invocations = {identity for row in case["runtime_metadata"] for identity in row["skill_records"]}
        for entry in result["skill_invocations"]:
            record = read_json(inside(result_root, entry["path"]))
            errors = validate_record(record)
            if errors or record["agent"] != task["agent"] or record["platform"] != task["platform"] or record["case_id"] != case["id"] or record["stage"] != task["stage"]:
                raise EncoreError("invalid Skill invocation record: " + "; ".join(errors or ["wrong task identity/stage"]))
            if record["id"] in seen_invocations:
                raise EncoreError("duplicate Skill invocation ID")
            seen_invocations.add(record["id"])
            invocation_records.append(record)
        selected = task.get("skill_route", {}).get("selected_skill")
        if selected and not any(record["skill_name"] == selected["name"] for record in invocation_records):
            raise EncoreError("selected Skill requires an actual-attempt or skipped record")
        stage_dir = {"Investigation": "investigation", "Prosecution": "prosecution", "Supplementary Investigation": "supplementary", "Joint": "joint", "Pre-Trial": "dossier", "Trial": "answers"}[task["stage"]]
        frozen = directory / task["agent"].lower() / stage_dir / task["task_id"]
        # Fresh attempt directories avoid overwriting an orphan created before a crash.
        frozen = frozen / f"submission-{task['attempts']:03d}"
        if frozen.exists():
            raise EncoreError("uncommitted submission files exist; recover or retry as a new attempt")
        report_path = frozen / "report.v1.md"
        write_new(report_path, result["report"])
        self._track(directory, case, report_path)
        artifacts = []
        entries = [*result["artifacts"], *result["skill_invocations"]]
        for index, artifact in enumerate(entries):
            source = inside(result_root, artifact["path"])
            target = frozen / "artifacts" / f"{index:03d}-{source.name}"
            write_new(target, source.read_bytes())
            self._track(directory, case, target)
            path = target.relative_to(directory).as_posix()
            artifacts.append(path)
            case["evidence"].append({"path": path, "task_id": task["task_id"], "agent": task["agent"], "kind": artifact.get("kind", "skill-record"), "verification_status": "PENDING"})
        envelope = frozen / "submission.json"
        write_new(envelope, json.dumps(result, ensure_ascii=False, indent=2))
        self._track(directory, case, envelope)
        report = {"task_id": task["task_id"], "batch_id": task["batch_id"], "agent": task["agent"], "platform": task["platform"],
                  "stage": task["stage"], "round": task["round"], "path": report_path.relative_to(directory).as_posix(),
                  "sha256": digest(report_path), "artifacts": artifacts, "submitted_at": now(), "released": False,
                  "origin": "JOINT_EXPLORATION" if task["stage"] == "Joint" else "SYNTHETIC_MOCK" if task.get("result_source") == "MOCK" else "PLATFORM_EXECUTION"}
        report["progress"] = result.get("progress")
        report["execution_source"] = task.get("result_source", "MOCK" if case["execution_mode"] == "MOCK" else "NATIVE_CLI")
        case["reports"].append(report)
        case["runtime_metadata"].append({"task_id": task["task_id"], "agent": task["agent"], "platform": task["platform"], "model": result.get("model", "unavailable"), "model_version": result.get("model_version", "unavailable"), "time": now(), "skill_records": [r["id"] for r in invocation_records]})
        task["status"], task["submitted_at"] = "SUBMITTED", report["submitted_at"]
        task.pop("pid", None)
        self._save(directory, case, "REPORT_SUBMITTED", {"task": task["task_id"], "path": report["path"], "sha256": report["sha256"]})
        for record in invocation_records:
            self._save(directory, case, "SKILL_INVOCATION_RECORDED", {"task": task["task_id"], "id": record["id"], "status": record["status"]})
        self._finish(directory, case)

    def _finish(self, directory, case):
        batch = self._batch(case)
        if not batch or batch["complete"]:
            return
        submitted = [t for t in batch["tasks"] if case["tasks"][t]["status"] == "SUBMITTED"]
        if batch["stage"] == "Prosecution":
            if submitted and case["state"] == "PROSECUTION_IN_PROGRESS":
                move(case, "PROSECUTION_PARTIALLY_SUBMITTED")
            if len(submitted) == len(batch["tasks"]):
                move(case, "PROSECUTION_SUBMITTED")
        if len(submitted) != len(batch["tasks"]):
            self._save(directory, case, "BATCH_PENDING", {"batch": batch["id"]})
            return
        stage = batch["stage"]
        if stage == "Investigation":
            for report in case["reports"]:
                if report["batch_id"] == batch["id"]:
                    report.update({"released": True, "release_reference": f"INVESTIGATION_COMPLETED:{batch['id']}"})
            move(case, "INVESTIGATION_COMPLETED")
        elif stage in {"Supplementary Investigation", "Joint"}:
            for report in case["reports"]:
                if report["batch_id"] == batch["id"]:
                    report.update({"released": True, "release_reference": f"BATCH_COMPLETED:{batch['id']}"})
            if stage == "Joint":
                joint_path = directory / f"joint/round-{case['joint_round']:03d}/joint-report.v1.md"
                body = "# JOINT_EXPLORATION\n\nThis is a source index, not an inferred consensus.\n\n" + "\n".join(f"- {r['agent']}: {r['path']} (actual contribution; see original)" for r in case["reports"] if r["batch_id"] == batch["id"])
                self._write_derived(joint_path, body + "\n")
                self._track(directory, case, joint_path)
            progress = directory / f"supplementary/{batch['id']}-progress.json"
            self._write_derived(progress, json.dumps({"batch": batch["id"], "reports": submitted,
                                  "actual_progress": {r["agent"]: r["progress"] for r in case["reports"] if r["batch_id"] == batch["id"]}, "human_decision": "WAITING"}, ensure_ascii=False, indent=2))
            self._track(directory, case, progress)
            progress_document = directory / f"supplementary/{batch['id']}-progress.md"
            self._write_derived(progress_document, self._document("supplementary-investigation-report", case, read_json(progress)))
            self._track(directory, case, progress_document)
            move(case, "INVESTIGATION_COMPLETED" if stage == "Joint" and case["prosecution_round"] == 0 else "WAITING_FOR_HUMAN_DECISION")
        elif stage == "Pre-Trial":
            dossier = directory / f"trial/dossier/{batch['id']}/court-dossier.v1.md"
            original = next(r for r in case["reports"] if r["batch_id"] == batch["id"])
            text = inside(directory, original["path"]).read_text(encoding="utf-8")
            annex = {"drafter": case["drafter"], "original_reports": [{"path": r["path"], "agent": r["agent"], "stage": r["stage"]} for r in case["reports"]], "waivers": case["waivers"], "evidence": case["evidence"], "unresolved_disputes": "See original reports; no automatic consensus or scientific judgment.", "authorizations": case["authorizations"], "runtime_metadata": case["runtime_metadata"], "procedure_summary": case["tasks"][batch["tasks"][0]].get("procedure_summary", {}), "isolation": "PROCEDURAL"}
            compiled = text + "\n\n## Mandatory provenance and disclosure annex\n\n```json\n" + json.dumps(annex, ensure_ascii=False, indent=2) + "\n```\n"
            version = 1
            while dossier.exists() and dossier.read_bytes() != compiled.encode("utf-8"):
                version += 1
                dossier = dossier.with_name(f"court-dossier.v{version}.md")
            self._write_derived(dossier, compiled)
            self._track(directory, case, dossier)
            previous_dossier = case.get("dossier")
            case["dossier"] = dossier.relative_to(directory).as_posix()
            if version > 1 and previous_dossier != case["dossier"]:
                self._save(directory, case, "DOSSIER_REBUILT_FROM_FROZEN_REPORT", {"path": case["dossier"], "preserved_versions": version - 1})
            original.update({"released": True, "release_reference": f"READY_FOR_TRIAL:{batch['id']}"})
            move(case, "READY_FOR_TRIAL")
        elif stage == "Trial":
            move(case, "WAITING_FOR_HUMAN_VERDICT")
        batch["complete"] = True
        self._save(directory, case, "BATCH_COMPLETED", {"batch": batch["id"], "stage": stage})

    @staticmethod
    def _write_derived(path, text):
        if Path(path).exists():
            if Path(path).read_bytes() != text.encode("utf-8"):
                raise EncoreError("existing derived artifact differs; original was preserved")
        else:
            write_new(path, text)

    def _run(self, directory, case, execute=False, retry=False, agents=None):
        adapters = self._platforms(directory, case)
        if adapters is None:
            return case
        batch = self._batch(case)
        if not batch or batch["complete"]:
            return case
        self._finish(directory, case)  # reconcile a crash after a committed submission
        if batch["complete"]:
            return case
        if execute:
            self._save(directory, case, "EXECUTION_CONFIRMED", {"batch": batch["id"], "timeout_seconds": self.timeout})
        for task_id in batch["tasks"]:
            task = case["tasks"][task_id]
            index = batch["tasks"].index(task_id)
            if index and (task.get("peer_review") or task["stage"] == "Joint") and case["tasks"][batch["tasks"][index - 1]]["status"] != "SUBMITTED":
                continue
            if agents and task["agent"] not in agents:
                continue
            if task["status"] == "SUBMITTED" or task["status"] == "WAITING_MANUAL":
                continue
            if task["status"] in {"RUNNING", "PREPARING"}:
                raise EncoreError(f"unresolved interrupted task {task_id}; resume with --confirm-stopped {task_id} before retry")
            if task["status"] != "PLANNED" and not retry:
                continue
            try:
                workspace, prompt = self._prepare(directory, case, task)
                task["result_source"] = "MOCK" if isinstance(adapters[task["agent"]], MockAdapter) else "NATIVE_CLI"
                task["status"] = "RUNNING"
                self._save(directory, case, "AGENT_TASK_STARTED", {"task": task_id, "agent": task["agent"], "platform": task["platform"]})

                def started(pid):
                    task["pid"] = pid
                    self._save(directory, case, "PROCESS_STARTED", {"task": task_id, "pid": pid})

                result = adapters[task["agent"]].submit_task(task, workspace, prompt, self.timeout, execute, started)
                if result["status"] == "COMPLETED":
                    self._accept(directory, case, task, adapters[task["agent"]].collect_result(task, workspace), workspace)
                else:
                    task["status"] = result["status"]
                    task.pop("pid", None)
                    self._save(directory, case, "TASK_HANDOFF" if task["status"] == "WAITING_MANUAL" else "TASK_FAILED", {"task": task_id, "status": task["status"]})
                    if isinstance(adapters[task["agent"]], NativeAdapter) and task["status"] in {"FAILED", "TIMED_OUT", "INTERRUPTED"}:
                        move(case, "SUSPENDED_PLATFORM_UNAVAILABLE")
                        self._save(directory, case, "CASE_SUSPENDED", {"failed_native_task": task_id, "reason": "native execution did not complete; operator must restore availability before continuation"})
                        return case
            except (OSError, ValueError, KeyError) as exc:
                if task["status"] == "SUBMITTED":
                    self._save(directory, case, "BATCH_RECONCILIATION_REQUIRED", {"task": task_id, "error": str(exc)})
                    raise EncoreError("report committed; use resume/run to reconcile batch completion") from exc
                task["status"] = "FAILED"
                task.pop("pid", None)
                self._save(directory, case, "TASK_FAILED", {"task": task_id, "error": str(exc)})
                if isinstance(exc, OSError) and isinstance(adapters[task["agent"]], NativeAdapter):
                    move(case, "SUSPENDED_PLATFORM_UNAVAILABLE")
                    self._save(directory, case, "CASE_SUSPENDED", {"failed_native_task": task_id, "reason": "native process/IO could not be used"})
                    return case
        self._finish(directory, case)
        return case

    def investigate(self, identity, execute=False, retry=False):
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            self._verify(directory, case)
            if case["state"] == "CREATED":
                move(case, "PLATFORM_CHECK")
                self._save(directory, case, "PLATFORM_CHECK_STARTED")
                if self._platforms(directory, case) is None:
                    return deepcopy(case)
                move(case, "INVESTIGATION_IN_PROGRESS")
                self._new_batch(directory, case, "Investigation", list(ROLES),
                                "独立调查：问题、文献、创新、理论、算法、实验、可行性、风险；仅用同版本基础材料。",
                                case["authorizations"][0]["id"])
            elif case["state"] != "INVESTIGATION_IN_PROGRESS":
                raise EncoreError("investigation requires CREATED or its unfinished investigation node")
            return deepcopy(self._run(directory, case, execute, retry))

    def prosecute(self, identity, execute=False, retry=False, operator=None, statement=None):
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            self._verify(directory, case)
            if case["state"] in {"INVESTIGATION_COMPLETED", "WAITING_FOR_HUMAN_DECISION"}:
                if case["state"] == "WAITING_FOR_HUMAN_DECISION":
                    authorization = self._authorization(directory, case, operator, statement, "new-prosecution-round")
                else:
                    authorization = case["authorizations"][0]["id"]
                if not any(r["stage"] in {"Investigation", "Joint"} and r.get("released") for r in case["reports"]):
                    raise EncoreError("no released research exists to prosecute")
                if self._platforms(directory, case) is None:
                    return deepcopy(case)
                case["prosecution_round"] += 1
                move(case, "PROSECUTION_IN_PROGRESS")
                batch = self._new_batch(directory, case, "Prosecution", list(ROLES),
                                        "双向独立检察：审查对方已释放研究，列支持/反对证据、理论、技术、实验、创新价值及补充问题；不得终止方向。", authorization)
                batch["review_targets"] = [r["path"] for r in case["reports"] if r["stage"] != "Prosecution" and r.get("released")]
                self._save(directory, case, "PROSECUTION_TARGETS_FIXED", {"batch": batch["id"], "targets": batch["review_targets"]})
            elif case["state"] not in {"PROSECUTION_IN_PROGRESS", "PROSECUTION_PARTIALLY_SUBMITTED"}:
                raise EncoreError("prosecution cannot start at this state")
            return deepcopy(self._run(directory, case, execute, retry))

    def run(self, identity, execute=False, retry=False, agents=None):
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            self._verify(directory, case)
            if case["state"] in {"SUSPENDED_PLATFORM_UNAVAILABLE", "DEFERRED", "ARCHIVED", "WAITING_FOR_HUMAN_DECISION"}:
                raise EncoreError("case is waiting/paused; explicit human decision or resume is required")
            return deepcopy(self._run(directory, case, execute, retry, agents))

    def submit(self, identity, task_id, result_file, operator, statement):
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            self._verify(directory, case)
            if case["state"] in {"SUSPENDED_PLATFORM_UNAVAILABLE", "DEFERRED", "ARCHIVED"}:
                raise EncoreError("paused/archived cases cannot submit new research")
            task = case["tasks"].get(task_id)
            if not task or task["status"] not in {"WAITING_MANUAL", "FAILED", "INTERRUPTED", "TIMED_OUT"}:
                raise EncoreError("task is not awaiting a handoff result, or already submitted")
            if self._platforms(directory, case) is None:
                return deepcopy(case)
            self._authorization(directory, case, operator, statement, "submit-actual-platform-result")
            result_file = Path(result_file).resolve()
            task["result_source"] = "HUMAN_ATTESTED_HANDOFF"
            self._accept(directory, case, task, read_json(result_file), result_file.parent)
            return deepcopy(case)

    def unseal(self, identity):
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            self._verify(directory, case)
            batch = self._batch(case)
            reports = [r for r in case["reports"] if batch and r["batch_id"] == batch["id"]]
            if case["state"] != "PROSECUTION_SUBMITTED" or not batch or batch["stage"] != "Prosecution" or {r["agent"] for r in reports} != set(ROLES):
                self._save(directory, case, "UNSEAL_DENIED", {"reason": "both same-round formal submissions are required"})
                raise EncoreError("cannot unseal before both same-round reports are formally submitted")
            if self._platforms(directory, case) is None:
                return deepcopy(case)
            for report in reports:
                report.update({"released": True, "release_reference": f"PROSECUTION_UNSEALED:{batch['id']}"})
            move(case, "PROSECUTION_UNSEALED")
            self._save(directory, case, "REPORTS_UNSEALED", {"round": batch["round"], "paths": [r["path"] for r in reports]})
            return deepcopy(case)

    def material(self, identity, agent, path):
        """Role-scoped material lookup. Does not grant OS filesystem containment."""
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            self._verify(directory, case)
            if agent not in ROLES:
                raise EncoreError("unknown role")
            target = inside(directory, path)
            allowed = {"shared/case-brief.md", *case["baseline"]}
            if case.get("dossier"):
                allowed.add(case["dossier"])
            for report in case["reports"]:
                if report["agent"] == agent or report.get("released"):
                    allowed.update([report["path"], *report["artifacts"]])
            relative = target.relative_to(directory).as_posix()
            if relative not in allowed:
                self._save(directory, case, "MATERIAL_ACCESS_DENIED", {"agent": agent, "path": relative})
                raise EncoreError("material is not released to this role")
            return target.read_bytes()

    def supplement(self, identity, operator, statement, agents=None, execute=False, no_peer_review=False):
        agents = list(agents or ROLES)
        if not agents or not set(agents) <= set(ROLES):
            raise EncoreError("select Carbon, GPT or both")
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            self._verify(directory, case)
            if case["state"] not in {"PROSECUTION_UNSEALED", "WAITING_FOR_HUMAN_DECISION", "PRE_TRIAL", "WAITING_FOR_DRAFTER", "READY_FOR_TRIAL", "TRIAL_IN_PROGRESS", "WAITING_FOR_HUMAN_VERDICT", "SUPPLEMENTARY_INVESTIGATION"}:
                raise EncoreError("supplementary investigation needs a released review or human remand")
            current = self._batch(case)
            if current and not current["complete"]:
                raise EncoreError("finish or resume the active batch; do not start a duplicate round")
            authorization = self._authorization(directory, case, operator, statement, "supplementary-round")
            if self._platforms(directory, case) is None:
                return deepcopy(case)
            if no_peer_review and not any(w["rule"] == "assigned-review" and w["scope"] in {"case", f"supplementary-round:{case['supplement_round'] + 1}"} for w in case["waivers"]):
                raise EncoreError("waive assigned-review explicitly before omitting its peer review")
            if case["state"] != "SUPPLEMENTARY_INVESTIGATION":
                move(case, "SUPPLEMENTARY_INVESTIGATION")
            case["supplement_round"] += 1
            requested_agents = agents[:]
            if len(agents) == 1 and not no_peer_review:
                agents.append(next(a for a in ROLES if a != agents[0]))
            batch = self._new_batch(directory, case, "Supplementary Investigation", agents, statement, authorization)
            if len(requested_agents) == 1 and len(agents) == 2:
                case["tasks"][batch["tasks"][1]]["peer_review"] = True
                case["tasks"][batch["tasks"][1]]["purpose"] = "复核本轮指定调查；区分新增证据、方案变化、已解决/未解决问题和下一轮计划。"
                self._save(directory, case, "ASSIGNED_REVIEW_PLANNED", {"task": batch["tasks"][1]})
            return deepcopy(self._run(directory, case, execute))

    def joint(self, identity, operator, statement, mode="INDEPENDENT_THEN_JOINT", execute=False):
        if mode not in {"INDEPENDENT_THEN_JOINT", "DIRECT_JOINT"}:
            raise EncoreError("unknown joint mode")
        if mode == "INDEPENDENT_THEN_JOINT":
            current = self.status(identity)
            if current["state"] == "CREATED":
                # This command starts the required independent work. Repeating joint
                # after collection uses those originals instead of re-running them.
                human(operator, statement)
                return self.investigate(identity, execute)
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            self._verify(directory, case)
            if case["state"] not in {"CREATED", "INVESTIGATION_COMPLETED", "PROSECUTION_UNSEALED", "WAITING_FOR_HUMAN_DECISION", "PRE_TRIAL", "TRIAL_IN_PROGRESS", "WAITING_FOR_HUMAN_VERDICT"}:
                raise EncoreError("joint exploration cannot bypass an unfinished independent/ sealed batch")
            authorization = self._authorization(directory, case, operator, statement, "joint-exploration")
            if self._platforms(directory, case) is None:
                return deepcopy(case)
            origin = case["state"]
            if origin == "CREATED":
                if mode != "DIRECT_JOINT":
                    raise EncoreError("independent pre-study is not complete")
                self._waiver(directory, case, "joint-prestudy", "明确直接联合，原因见人类指示；未另说明时不推定原因。", "initial independent pre-study", operator, statement)
            case["joint_round"] += 1
            move(case, "JOINT_EXPLORATION")
            self._new_batch(directory, case, "Joint", list(ROLES), "JOINT_EXPLORATION: " + statement, authorization, origin=origin)
            return deepcopy(self._run(directory, case, execute))

    def _waiver(self, directory, case, rule, reason, scope, operator, statement):
        record = {**human(operator, statement), "id": f"WR-{len(case['waivers']) + 1:03d}", "rule": rule,
                  "reason": reason or "未说明", "scope": scope, "independence_impact": "procedural independence is reduced in the specified scope",
                  "reliability_impact": "not independent corroboration; scientific evidence still requires review"}
        if rule not in {"prosecution", "joint-prestudy", "assigned-review", "independent-investigation", "pretrial-organization"}:
            raise EncoreError("this interface only accepts procedural waivers; integrity/identity/human verdict cannot be waived")
        path = directory / "waivers" / f"{record['id']}.md"
        record["path"] = path.relative_to(directory).as_posix()
        write_new(path, self._document("waiver-record", case, record))
        self._track(directory, case, path)
        case["waivers"].append(record)
        self._save(directory, case, "PROCEDURE_WAIVED", {"id": record["id"], "rule": rule, "scope": scope})
        return record

    def waive(self, identity, rule, reason, scope, operator, statement):
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            self._verify(directory, case)
            if case["state"] in {"SUSPENDED_PLATFORM_UNAVAILABLE", "ARCHIVED"}:
                raise EncoreError("cannot change procedure while suspended/archived")
            return self._waiver(directory, case, rule, reason, scope, operator, statement)

    def prepare_trial(self, identity, operator, statement, drafter=None, execute=False):
        if drafter is not None and drafter not in ROLES:
            raise EncoreError("drafter must be Carbon or GPT")
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            self._verify(directory, case)
            allowed = {"PROSECUTION_UNSEALED", "WAITING_FOR_HUMAN_DECISION", "PRE_TRIAL", "WAITING_FOR_DRAFTER"}
            if case["state"] == "INVESTIGATION_COMPLETED" and any(w["rule"] == "prosecution" and w["scope"] in {"case", "whole prosecution"} for w in case["waivers"]):
                allowed.add("INVESTIGATION_COMPLETED")
            if case["state"] not in allowed:
                raise EncoreError("pre-trial requires completed/unsealed prosecution or its explicit whole-procedure waiver")
            current = self._batch(case)
            if current and not current["complete"]:
                if current["stage"] == "Pre-Trial" and drafter is not None and all(case["tasks"][t]["status"] in {"INTERRUPTED", "FAILED", "TIMED_OUT"} for t in current["tasks"]):
                    for task_id in current["tasks"]:
                        case["tasks"][task_id]["status"] = "CANCELLED"
                    current.update({"complete": True, "outcome": "CANCELLED_BY_HUMAN_REDESIGNATION"})
                else:
                    raise EncoreError("finish the active draft or confirm its process stopped before redesignation; no duplicate draft was started")
            authorization = self._authorization(directory, case, operator, statement, "enter-pretrial" if drafter is None else "designate-drafter")
            if self._platforms(directory, case) is None:
                return deepcopy(case)
            move(case, "PRE_TRIAL")
            if drafter is None:
                move(case, "WAITING_FOR_DRAFTER")
                self._save(directory, case, "DRAFTER_REQUIRED")
                return deepcopy(case)
            case["drafter"] = {"agent": drafter, "authorization_reference": authorization}
            self._new_batch(directory, case, "Pre-Trial", [drafter], statement, authorization)
            return deepcopy(self._run(directory, case, execute))

    def trial(self, identity, operator, statement):
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            self._verify(directory, case)
            if case["state"] != "READY_FOR_TRIAL" or not case.get("dossier"):
                raise EncoreError("court dossier is not ready")
            self._authorization(directory, case, operator, statement, "begin-human-trial")
            if self._platforms(directory, case) is None:
                return deepcopy(case)
            move(case, "TRIAL_IN_PROGRESS")
            self._save(directory, case, "HUMAN_TRIAL_STARTED", {"dossier": case["dossier"]})
            move(case, "WAITING_FOR_HUMAN_VERDICT")
            self._save(directory, case, "HUMAN_VERDICT_REQUIRED")
            return deepcopy(case)

    def question(self, identity, agent, operator, statement, execute=False):
        if agent not in ROLES:
            raise EncoreError("choose the actual target role")
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            self._verify(directory, case)
            if case["state"] not in {"TRIAL_IN_PROGRESS", "WAITING_FOR_HUMAN_VERDICT"}:
                raise EncoreError("questions require a human trial")
            current = self._batch(case)
            if current and not current["complete"]:
                raise EncoreError("collect or resolve the active court question before creating another task")
            authorization = self._authorization(directory, case, operator, statement, "human-court-question")
            if self._platforms(directory, case) is None:
                return deepcopy(case)
            move(case, "TRIAL_IN_PROGRESS")
            self._new_batch(directory, case, "Trial", [agent], statement, authorization)
            return deepcopy(self._run(directory, case, execute))

    def verdict(self, identity, decision, reason, operator, statement):
        decision = ALIASES.get(decision, decision)
        if decision not in VERDICTS or not reason:
            raise EncoreError("a recognized human decision and reason are required")
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            self._verify(directory, case)
            if case["state"] not in {"TRIAL_IN_PROGRESS", "WAITING_FOR_HUMAN_VERDICT"}:
                raise EncoreError("final human decision requires an active human trial")
            authorization = self._authorization(directory, case, operator, statement, "human-verdict")
            record = {"decision": decision, "reason": reason, "human": operator, "authorization_reference": authorization, "time": now()}
            path = directory / f"trial/verdict/verdict.v{len(case['verdicts']) + 1}.json"
            write_new(path, json.dumps(record, ensure_ascii=False, indent=2))
            self._track(directory, case, path)
            document = path.with_suffix(".md")
            self._write_derived(document, self._document("verdict", case, record))
            self._track(directory, case, document)
            case["verdicts"].append({**record, "path": path.relative_to(directory).as_posix()})
            move(case, VERDICTS[decision])
            self._save(directory, case, "HUMAN_VERDICT_RECORDED", {"decision": decision, "path": path.relative_to(directory).as_posix()})
            return deepcopy(case)

    def pause(self, identity, operator, statement):
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            if case["state"] in {"ADOPTED", "REJECTED", "ARCHIVED", "DEFERRED", "SUSPENDED_PLATFORM_UNAVAILABLE"}:
                raise EncoreError("case is already paused or terminal")
            self._authorization(directory, case, operator, statement, "human-pause")
            case["human_pause"] = {"state": case["state"], "node": case["active_batch"]}
            case["state"] = "DEFERRED"  # an explicit human pause, not platform unavailability
            self._save(directory, case, "CASE_PAUSED_BY_HUMAN")
            return deepcopy(case)

    def resume(self, identity, operator, statement, confirm_stopped=()):
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            self._verify(directory, case)
            self._authorization(directory, case, operator, statement, "resume-last-confirmed-node")
            if case["state"] == "ARCHIVED":
                raise EncoreError("archived cases cannot restart")
            # Native child handles cannot be safely reattached after a parent crash.
            # Do not kill an old PID that could now belong to an unrelated process.
            for task in case["tasks"].values():
                if task["status"] == "WAITING_MANUAL" and task["task_id"] in confirm_stopped:
                    task["status"] = "INTERRUPTED"
                if task["status"] in {"RUNNING", "PREPARING"}:
                    if task["task_id"] not in confirm_stopped:
                        raise EncoreError(f"confirm the old process has stopped: --confirm-stopped {task['task_id']}")
                    task["status"] = "INTERRUPTED"
                    task.pop("pid", None)
            if case["state"] == "SUSPENDED_PLATFORM_UNAVAILABLE":
                interrupted = case["suspension"]["state"]
                if self._platforms(directory, case) is None:
                    return deepcopy(case)
                case["state"] = "CREATED" if interrupted == "PLATFORM_CHECK" else interrupted
            elif case["state"] == "DEFERRED":
                if self._platforms(directory, case) is None:
                    return deepcopy(case)
                case["state"] = case.get("human_pause", {}).get("state", "TRIAL_IN_PROGRESS")
            self._save(directory, case, "CASE_RESUMED", {"active_batch": case["active_batch"]})
            return deepcopy(case)

    def archive(self, identity, operator, statement):
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            self._verify(directory, case)
            if case["state"] not in {"ADOPTED", "REJECTED", "DEFERRED"}:
                raise EncoreError("archive requires the human's adopted/rejected/deferred outcome")
            self._authorization(directory, case, operator, statement, "archive")
            summary = {"id": case["id"], "question": case["spec"]["question"], "outcome": case["state"],
                       "reports": len(case["reports"]), "waivers": [w["id"] for w in case["waivers"]], "verdicts": case["verdicts"],
                       "note": "Administrative summary only; scientific conclusions are in the original reports and human verdict."}
            path = directory / "archive-summary.json"
            write_new(path, json.dumps(summary, ensure_ascii=False, indent=2))
            self._track(directory, case, path)
            move(case, "ARCHIVED")
            self._save(directory, case, "CASE_ARCHIVED")
            return deepcopy(case)

    def export(self, identity, output, operator, statement, agent=None):
        with self.store.lock(identity) as directory:
            case = self.store.load(directory)
            self._verify(directory, case)
            self._authorization(directory, case, operator, statement, "export-role-view" if agent else "export-full-human-archive")
            output = Path(output).resolve()
            if output.is_relative_to(directory):
                raise EncoreError("export ZIP must be outside the case directory")
            if agent:
                if agent not in ROLES:
                    raise EncoreError("unknown role")
                allowed = {"shared/case-brief.md", *case["baseline"]}
                if case.get("dossier"):
                    allowed.add(case["dossier"])
                for report in case["reports"]:
                    if report["agent"] == agent or report.get("released"):
                        allowed.update([report["path"], *report["artifacts"]])
                paths = [inside(directory, name) for name in sorted(allowed)]
            else:
                paths = [path for path in directory.rglob("*") if path.is_file() and path.name != ".lock"]
            output.parent.mkdir(parents=True, exist_ok=True)
            with ZipFile(output, "x", ZIP_DEFLATED) as archive:
                for path in paths:
                    if not path.resolve().is_relative_to(directory):
                        raise EncoreError("export found an out-of-case linked file")
                    archive.write(path, path.relative_to(directory).as_posix())
            self._save(directory, case, "CASE_EXPORTED", {"agent_view": agent, "file_count": len(paths), "sha256": digest(output)})
            return {"path": str(output), "files": len(paths), "sha256": digest(output), "view": agent or "HUMAN_FULL_ARCHIVE"}
