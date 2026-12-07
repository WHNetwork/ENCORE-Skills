"""Two native research Agents, explicit human choices, and local project state."""
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import shutil
from uuid import uuid4
from zipfile import ZipFile, ZIP_DEFLATED

from .adapters import AntigravityAdapter, CodexAdapter, MockAdapter, NativeAdapter, RESULT_SCHEMA, validate_result
from .core import DECISIONS, EncoreError, ROLES, SKILL, STAGES, human, inside, move, now
from .storage import ProjectStore, read_json, write_new
from .skills import route_task, validate_record

DOCUMENTS = {
    "Independent Research": "independent-research-report",
    "Cross Review": "cross-review-report",
    "Follow-up Research": "follow-up-research-report",
    "Joint Exploration": "joint-exploration-report",
    "Research Synthesis": "research-synthesis-report",
    "Human Review": "follow-up-research-report",
}


class Orchestrator:
    def __init__(self, root="projects", adapters=None, timeout=900):
        self.store, self.adapters, self.timeout = ProjectStore(root), adapters, timeout

    def _save(self, directory, project, event, details=None):
        self.store.commit(directory, project, event, details)

    @staticmethod
    def _document(kind, project, data):
        template = (SKILL / "templates" / f"{kind}.md").read_text(encoding="utf-8")
        return template.replace("PROJECT-ID", project["id"]) + "\n\n## Recorded data\n\n```json\n" + json.dumps(data, ensure_ascii=False, indent=2) + "\n```\n"

    def _instruction(self, project, operator, statement, action):
        record = {**human(operator, statement), "id": f"HI-{len(project['instructions']) + 1:04d}", "action": action}
        project["instructions"].append(record)
        return record["id"]

    def create(self, spec, operator, statement, identity=None, mock=False):
        if not isinstance(spec, dict) or not spec.get("question") or not spec.get("goal"):
            raise EncoreError("project specification requires question and goal")
        if spec.get("research_mode", "STANDARD") not in {"STANDARD", "DEEP", "OPEN_RESEARCH"}:
            raise EncoreError("unknown research depth")
        confirmation = human(operator, statement)
        sources = [Path(path).resolve() for path in spec.get("materials", [])]
        registries = {agent: Path(path).resolve() for agent, path in spec.get("registries", {}).items()}
        if not set(registries) <= set(ROLES):
            raise EncoreError("registries must belong to Carbon or GPT")
        if any(not path.is_file() for path in [*sources, *registries.values()]):
            raise EncoreError("materials and registries must be existing files")
        identity = identity or f"PROJECT-{datetime.now().strftime('%Y%m%d')}-{uuid4().hex[:8]}"
        with self.store.lock(identity, create=True) as directory:
            project = {"id": identity, "encore_version": "0.4.1", "state": "CREATED", "created_at": now(),
                       "mode": "MOCK" if mock else "AUTOMATED", "spec": deepcopy(spec), "baseline": [],
                       "tasks": {}, "batches": [], "active_batch": None, "reports": [], "instructions": [],
                       "exceptions": [], "evidence": [], "runtime_metadata": [], "organizer": None,
                       "summary": None, "decisions": [], "rounds": {"review": 0, "follow-up": 0, "joint": 0}}
            for index, path in enumerate(sources, 1):
                target = directory / "shared/materials" / f"{index:03d}-{path.name}"
                write_new(target, path.read_bytes())
                project["baseline"].append(target.relative_to(directory).as_posix())
            brief_data = {k: v for k, v in spec.items() if k not in {"materials", "registries"}}
            write_new(directory / "shared/research-brief.md", self._document("research-brief", project, {"confirmation": confirmation, "specification": brief_data}))
            for agent, source in registries.items():
                write_new(directory / agent.lower() / "skill-registry.json", source.read_bytes())
            self._instruction(project, operator, statement, "create-project")
            self._save(directory, project, "PROJECT_CREATED", {"synthetic": mock})
            return deepcopy(project)

    def status(self, identity):
        with self.store.lock(identity) as directory:
            return self.store.load(directory)

    def _adapters(self, project):
        adapters = self.adapters or ({agent: MockAdapter(agent) for agent in ROLES} if project["mode"] == "MOCK"
                                     else {"Carbon": AntigravityAdapter(), "GPT": CodexAdapter()})
        if set(adapters) != set(ROLES) or any(a.agent != agent or a.platform != ROLES[agent] for agent, a in adapters.items()):
            raise EncoreError("adapter does not match its fixed platform identity")
        return adapters

    def _pause(self, directory, project, reason, source):
        if project["state"] != "PAUSED":
            project["pause"] = {"state": project["state"], "batch": project["active_batch"], "source": source, "reason": reason}
            project["state"] = "PAUSED"
        self._save(directory, project, "PROJECT_PAUSED", {"reason": reason, "source": source})

    def _platforms(self, directory, project):
        adapters = self._adapters(project)
        capabilities = {agent: adapter.capability_check() for agent, adapter in adapters.items()}
        missing = [agent for agent, result in capabilities.items() if not result.get("available") or not result.get("programmatic")]
        if missing:
            self._pause(directory, project, "native platform unavailable: " + ", ".join(missing), "platform")
            return None
        self._save(directory, project, "PLATFORMS_CHECKED", {"versions": {agent: c.get("version", "synthetic") for agent, c in capabilities.items()}})
        return adapters

    @staticmethod
    def _execution_required(project, execute):
        if project["mode"] == "AUTOMATED" and not execute:
            return {**deepcopy(project), "execution_required": True, "message": "Pass --execute to run native AI tasks; no task was started."}
        return None

    @staticmethod
    def _batch(project):
        return next((batch for batch in project["batches"] if batch["id"] == project["active_batch"]), None)

    def _available_for_new_batch(self, project):
        batch = self._batch(project)
        if batch and batch["status"] not in {"COMPLETED", "RELEASED", "CANCELLED"}:
            raise EncoreError("finish the active batch and release both reviews before starting another")

    def _plan(self, project, stage, agents, purpose, reference):
        agents = list(dict.fromkeys(agents))
        key = {"Cross Review": "review", "Follow-up Research": "follow-up", "Joint Exploration": "joint"}.get(stage)
        if key:
            project["rounds"][key] += 1
        batch = {"id": f"B{len(project['batches']) + 1:04d}", "stage": stage, "round": project["rounds"].get(key, 1),
                 "tasks": [], "status": "PLANNED"}
        for agent in agents:
            identity = f"{batch['id']}-{agent}"
            task = {"task_id": identity, "project_id": project["id"], "batch_id": batch["id"], "agent": agent,
                    "platform": ROLES[agent], "stage": stage, "round": batch["round"], "document_type": DOCUMENTS[stage],
                    "purpose": purpose, "authorization_reference": reference, "status": "PLANNED", "attempts": 0,
                    "capabilities": project["spec"].get("capabilities", {}).get(agent, [])}
            project["tasks"][identity] = task
            batch["tasks"].append(identity)
        project["batches"].append(batch)
        project["active_batch"] = batch["id"]
        move(project, STAGES[stage])
        return batch

    def _inputs(self, project, task):
        rows = [{"source": p, "owner": "human", "kind": "baseline", "origin_stage": "Independent Research"}
                for p in ["shared/research-brief.md", *project["baseline"]]]
        if task["stage"] == "Independent Research":
            return rows
        for report in project["reports"]:
            same_joint = task["stage"] == "Joint Exploration" and report["batch_id"] == task["batch_id"]
            if not (report["released"] or report["agent"] == task["agent"] or same_joint):
                continue
            if task["stage"] == "Cross Review" and report["stage"] == "Cross Review" and report["round"] == task["round"]:
                continue
            for path in [report["path"], *report["artifacts"]]:
                row = {"source": path, "owner": report["agent"], "kind": "review" if report["stage"] == "Cross Review" else "research-or-artifact",
                       "origin_stage": report["stage"], "round": report["round"],
                       "release": {"reference": report.get("release_reference", "authorized-joint-contribution")}}
                if report["stage"] == "Cross Review":
                    row["release"].update({"round": report["round"], "submissions": [
                        {"agent": r["agent"], "round": r["round"], "frozen": True, "submitted_at": r["submitted_at"]}
                        for r in project["reports"] if r["stage"] == "Cross Review" and r["round"] == report["round"]]})
                rows.append(row)
        if task["stage"] in {"Research Synthesis", "Human Review"}:
            rows += [{"source": item["path"], "owner": "human", "kind": "procedure-exception", "origin_stage": "Research Synthesis"} for item in project["exceptions"]]
        return rows

    def _prepare(self, directory, project, task):
        task["attempts"] += 1
        relative = f"{task['agent'].lower()}/workspace/{task['task_id']}/attempt-{task['attempts']:03d}"
        workspace = inside(directory, relative)
        workspace.mkdir(parents=True, exist_ok=False)
        task["workspace"] = relative
        task["status"] = "RUNNING"
        self._batch(project)["status"] = "RUNNING"
        self._save(directory, project, "TASK_STARTED", {"task": task["task_id"], "attempt": task["attempts"]})
        inputs = []
        for index, row in enumerate(self._inputs(project, task)):
            target = workspace / "inputs" / f"{index:03d}-{Path(row['source']).name}"
            write_new(target, inside(directory, row["source"]).read_bytes())
            inputs.append({**row, "path": str(target.resolve())})
        task["input_manifest"] = [{**row, "path": Path(row["path"]).relative_to(workspace).as_posix()} for row in inputs]
        registry_path = directory / task["agent"].lower() / "skill-registry.json"
        registry = read_json(registry_path if registry_path.exists() else SKILL / "config/skill-registry.yaml")
        task["skill_route"] = route_task(registry, task, project, inputs)
        write_new(workspace / "skill-routing.json", json.dumps(task["skill_route"], ensure_ascii=False, indent=2))
        shutil.copytree(SKILL, workspace / ".agents/skills/encore", ignore=shutil.ignore_patterns("__pycache__", "tests"))
        payload = {k: v for k, v in task.items() if k not in {"workspace", "skill_route"}}
        payload["inputs"] = task["input_manifest"]
        if task["stage"] in {"Research Synthesis", "Human Review"}:
            payload["project_context"] = {"exceptions": project["exceptions"], "evidence": project["evidence"],
                                          "reports": project["reports"], "instructions": project["instructions"],
                                          "runtime_metadata": project["runtime_metadata"]}
        write_new(workspace / "task.json", json.dumps(payload, ensure_ascii=False, indent=2))
        write_new(workspace / "result-schema.json", json.dumps(RESULT_SCHEMA, ensure_ascii=False, indent=2))
        prompt = (f"ENCORE project {project['id']}; task {task['task_id']}.\n"
                  f"You are {task['agent']} on {task['platform']}, an equal independent research Agent.\n"
                  f"Stage: {task['stage']}; purpose: {task['purpose']}\n"
                  "Both Agents may innovate and must assess theory, implementation, experiments and evidence. "
                  "Use the local ENCORE Skill and the supplied report template. Read project data only from task.json's inputs and your workspace. "
                  "Do not inspect parent project state, other role workspaces or unreleased review content. "
                  "This is procedural separation, not verified OS read containment. No additional Agent, no human decision, no global installation or push. "
                  "Inspect real platform Skill availability and reviewed dependencies; never execute unknown external Skill scripts. "
                  "Record actual Skill attempts, including failure/skipped records for any selected Skill. Outputs await evidence review.\n"
                  + ("JOINT_EXPLORATION: incorporate actual contributions and preserve remaining disagreements; do not claim independent corroboration.\n" if task["stage"] == "Joint Exploration" else "")
                  + "Return only the JSON object matching result-schema.json.\n\n"
                  + (SKILL / "templates" / f"{task['document_type']}.md").read_text(encoding="utf-8"))
        write_new(workspace / "prompt.md", prompt)
        return workspace, prompt

    def _complete(self, directory, project, batch):
        submitted = [project["tasks"][identity]["status"] == "SUBMITTED" for identity in batch["tasks"]]
        if batch["stage"] == "Cross Review":
            batch["status"] = "SUBMITTED" if all(submitted) else "PARTIALLY_SUBMITTED" if any(submitted) else "RUNNING"
            return
        batch["status"] = "COMPLETED" if all(submitted) else "RUNNING"
        if not all(submitted):
            return
        for report in project["reports"]:
            if report["batch_id"] == batch["id"]:
                report.update({"released": True, "release_reference": f"batch-completed:{batch['id']}"})
        if batch["stage"] in {"Follow-up Research", "Joint Exploration"}:
            move(project, "WAITING_FOR_HUMAN_DECISION")
        elif batch["stage"] == "Research Synthesis":
            project["summary"] = next(r["path"] for r in project["reports"] if r["batch_id"] == batch["id"])

    def _accept(self, directory, project, task, result, workspace):
        validate_result(task, result, workspace)
        records = []
        seen = {identity for row in project["runtime_metadata"] for identity in row["skill_records"]}
        for entry in result["skill_invocations"]:
            record = read_json(inside(workspace, entry["path"]))
            errors = validate_record(record)
            if errors or record["agent"] != task["agent"] or record["platform"] != task["platform"] or record["project_id"] != project["id"] or record["stage"] != task["stage"]:
                raise EncoreError("invalid Skill invocation record: " + "; ".join(errors or ["wrong project identity/stage"]))
            if record["id"] in seen:
                raise EncoreError("duplicate Skill invocation ID")
            seen.add(record["id"])
            records.append(record)
        selected = task["skill_route"].get("selected_skill")
        if selected and not any(record["skill_name"] == selected["name"] for record in records):
            raise EncoreError("selected Skill needs an actual-attempt or skipped record")
        updated = deepcopy(project)
        saved_task = updated["tasks"][task["task_id"]]
        folder = {"Independent Research": "research", "Cross Review": "review", "Follow-up Research": "follow-up",
                  "Joint Exploration": "joint", "Research Synthesis": "synthesis", "Human Review": "answers"}[task["stage"]]
        destination = directory / task["agent"].lower() / folder / task["task_id"] / f"submission-{task['attempts']:03d}"
        report_path = destination / "report.v1.md"
        write_new(report_path, result["report"])
        artifacts = []
        for index, item in enumerate([*result["artifacts"], *result["skill_invocations"]]):
            path = destination / "artifacts" / f"{index:03d}-{Path(item['path']).name}"
            write_new(path, inside(workspace, item["path"]).read_bytes())
            relative = path.relative_to(directory).as_posix()
            artifacts.append(relative)
            if "kind" in item:
                updated["evidence"].append({"path": relative, "agent": task["agent"], "kind": item["kind"], "verification_status": "PENDING"})
        updated["reports"].append({"task_id": task["task_id"], "batch_id": task["batch_id"], "agent": task["agent"],
                                  "stage": task["stage"], "round": task["round"], "path": report_path.relative_to(directory).as_posix(),
                                  "artifacts": artifacts, "submitted_at": now(), "released": False, "progress": result.get("progress"),
                                  "origin": "JOINT_EXPLORATION" if task["stage"] == "Joint Exploration" else "SYNTHETIC_MOCK" if project["mode"] == "MOCK" else "NATIVE_CLI"})
        updated["runtime_metadata"].append({"task_id": task["task_id"], "agent": task["agent"], "platform": task["platform"],
                                            "model": result.get("model", "unavailable"), "model_version": result.get("model_version", "unavailable"),
                                            "time": now(), "skill_records": [record["id"] for record in records]})
        saved_task.update({"status": "SUBMITTED", "submitted_at": now()})
        saved_task.pop("pid", None)
        self._complete(directory, updated, self._batch(updated))
        project.clear()
        project.update(updated)
        self._save(directory, project, "REPORT_SUBMITTED", {"task": task["task_id"], "path": report_path.relative_to(directory).as_posix()})

    def _run(self, directory, project, execute=False, retry=False, agents=None):
        adapters = self._platforms(directory, project)
        if adapters is None:
            return project
        batch = self._batch(project)
        if not batch or batch["status"] in {"COMPLETED", "SUBMITTED", "RELEASED", "CANCELLED"}:
            return project
        for index, identity in enumerate(batch["tasks"]):
            task = project["tasks"][identity]
            if agents and task["agent"] not in agents:
                continue
            if task["status"] == "SUBMITTED":
                continue
            if batch["stage"] == "Joint Exploration" and index and project["tasks"][batch["tasks"][index - 1]]["status"] != "SUBMITTED":
                continue
            if task["status"] == "RUNNING":
                raise EncoreError(f"confirm the old task stopped using project resume --confirm-stopped {identity}")
            if task["status"] != "PLANNED" and not retry:
                continue
            try:
                workspace, prompt = self._prepare(directory, project, task)

                def started(pid):
                    task["pid"] = pid
                    self._save(directory, project, "PROCESS_STARTED", {"task": identity, "pid": pid})

                result = adapters[task["agent"]].submit_task(task, workspace, prompt, self.timeout, execute, started)
                if result["status"] == "COMPLETED":
                    self._accept(directory, project, task, adapters[task["agent"]].collect_result(task, workspace), workspace)
                else:
                    task["status"] = result["status"]
                    task.pop("pid", None)
                    self._complete(directory, project, self._batch(project))
                    self._save(directory, project, "TASK_FAILED", {"task": identity, "status": task["status"]})
                    if isinstance(adapters[task["agent"]], NativeAdapter):
                        self._pause(directory, project, "native execution did not complete", "platform")
                        break
            except (OSError, ValueError, KeyError) as exc:
                task = project["tasks"][identity]
                if task["status"] == "SUBMITTED":
                    raise  # a post-commit log error must not undo the submitted report
                task["status"] = "FAILED"
                task.pop("pid", None)
                self._complete(directory, project, self._batch(project))
                self._save(directory, project, "TASK_FAILED", {"task": identity, "error": str(exc)})
                if isinstance(adapters[task["agent"]], NativeAdapter):
                    self._pause(directory, project, "native execution failed; restore the platform before retry", "platform")
                    break
        return project

    def research(self, identity, execute=False, retry=False):
        with self.store.lock(identity) as directory:
            project = self.store.load(directory)
            preview = self._execution_required(project, execute)
            if preview:
                return preview
            if project["state"] == "CREATED":
                self._plan(project, "Independent Research", list(ROLES), "Independent research: literature, ideas, theory, algorithms, experiments, evidence and uncertainty.", project["instructions"][0]["id"])
                self._save(directory, project, "RESEARCH_PLANNED")
            elif project["state"] != "INDEPENDENT_RESEARCH":
                raise EncoreError("independent research cannot start at this stage")
            return deepcopy(self._run(directory, project, execute, retry))

    def review(self, identity, execute=False, retry=False, operator=None, statement=None):
        with self.store.lock(identity) as directory:
            project = self.store.load(directory)
            preview = self._execution_required(project, execute)
            if preview:
                return preview
            batch = self._batch(project)
            if project["state"] != "CROSS_REVIEW":
                if project["state"] not in {"INDEPENDENT_RESEARCH", "WAITING_FOR_HUMAN_DECISION"}:
                    raise EncoreError("cross review requires completed research")
                self._available_for_new_batch(project)
                reference = self._instruction(project, operator, statement, "new-review-round") if project["state"] == "WAITING_FOR_HUMAN_DECISION" else project["instructions"][0]["id"]
                self._plan(project, "Cross Review", list(ROLES), "Independently review the other's released research: supporting and opposing evidence, theory, implementation, experiments, novelty and follow-up questions.", reference)
                self._save(directory, project, "REVIEWS_PLANNED")
            elif batch["status"] in {"SUBMITTED", "RELEASED"}:
                return deepcopy(project)
            return deepcopy(self._run(directory, project, execute, retry))

    def run(self, identity, execute=False, retry=False, agents=None):
        with self.store.lock(identity) as directory:
            project = self.store.load(directory)
            preview = self._execution_required(project, execute)
            if preview:
                return preview
            if project["state"] in {"PAUSED", "WAITING_FOR_HUMAN_DECISION", "ADOPTED", "REJECTED", "ARCHIVED"}:
                raise EncoreError("a human instruction or resume is required")
            return deepcopy(self._run(directory, project, execute, retry, agents))

    def release_reviews(self, identity):
        with self.store.lock(identity) as directory:
            project = self.store.load(directory)
            batch = self._batch(project)
            reports = [r for r in project["reports"] if batch and r["batch_id"] == batch["id"]]
            if project["state"] != "CROSS_REVIEW" or not batch or batch["status"] != "SUBMITTED" or {r["agent"] for r in reports} != set(ROLES):
                self._save(directory, project, "REVIEW_RELEASE_DENIED")
                raise EncoreError("both same-round review reports must be submitted")
            if self._platforms(directory, project) is None:
                return deepcopy(project)
            for report in reports:
                report.update({"released": True, "release_reference": f"reviews-released:{batch['id']}"})
            batch["status"] = "RELEASED"
            self._save(directory, project, "REVIEWS_RELEASED", {"round": batch["round"]})
            return deepcopy(project)

    def follow_up(self, identity, operator, statement, agents=None, execute=False):
        agents = list(agents or ROLES)
        if not agents or not set(agents) <= set(ROLES):
            raise EncoreError("select Carbon, GPT or both")
        with self.store.lock(identity) as directory:
            project = self.store.load(directory)
            preview = self._execution_required(project, execute)
            if preview:
                return preview
            if project["state"] not in {"CROSS_REVIEW", "WAITING_FOR_HUMAN_DECISION", "RESEARCH_SYNTHESIS", "HUMAN_REVIEW", "FOLLOW_UP_RESEARCH"}:
                raise EncoreError("follow-up requires reviewed research and a human instruction")
            self._available_for_new_batch(project)
            reference = self._instruction(project, operator, statement, "follow-up-round")
            self._plan(project, "Follow-up Research", agents, statement, reference)
            self._save(directory, project, "FOLLOW_UP_PLANNED")
            return deepcopy(self._run(directory, project, execute))

    def joint(self, identity, operator, statement, mode="INDEPENDENT_THEN_JOINT", execute=False):
        if mode not in {"INDEPENDENT_THEN_JOINT", "DIRECT_JOINT"}:
            raise EncoreError("unknown joint exploration mode")
        human(operator, statement)
        if mode == "INDEPENDENT_THEN_JOINT" and self.status(identity)["state"] == "CREATED":
            return self.research(identity, execute)
        with self.store.lock(identity) as directory:
            project = self.store.load(directory)
            preview = self._execution_required(project, execute)
            if preview:
                return preview
            if project["state"] not in {"CREATED", "INDEPENDENT_RESEARCH", "CROSS_REVIEW", "WAITING_FOR_HUMAN_DECISION", "RESEARCH_SYNTHESIS", "HUMAN_REVIEW"}:
                raise EncoreError("joint exploration cannot bypass an unfinished batch")
            self._available_for_new_batch(project)
            reference = self._instruction(project, operator, statement, "joint-exploration")
            if project["state"] == "CREATED":
                self._exception(directory, project, "joint-prestudy", "Direct joint exploration explicitly requested.", "initial-prestudy", operator, statement,
                                "Shared research; no independent pre-study.", "Not two independently obtained findings.")
            self._plan(project, "Joint Exploration", list(ROLES), "JOINT_EXPLORATION: " + statement, reference)
            self._save(directory, project, "JOINT_EXPLORATION_PLANNED")
            return deepcopy(self._run(directory, project, execute))

    def _exception(self, directory, project, rule, reason, scope, operator, statement, independence_impact, reliability_impact):
        if rule in {"agent-identity", "human-decision", "record-integrity", "research-honesty"}:
            raise EncoreError("identity, honest records and human decision authority are not procedural options")
        record = {**human(operator, statement), "id": f"PE-{len(project['exceptions']) + 1:03d}", "rule": rule, "reason": reason,
                  "scope": scope, "independence_impact": independence_impact, "reliability_impact": reliability_impact}
        record["path"] = f"output/procedure-exceptions/{record['id']}.md"
        write_new(directory / record["path"], self._document("procedure-exception-record", project, record))
        project["exceptions"].append(record)
        return record

    def override(self, identity, rule, reason, scope, operator, statement, independence_impact="Not separately specified; see the human instruction.", reliability_impact="Not separately specified; evidence still needs review."):
        with self.store.lock(identity) as directory:
            project = self.store.load(directory)
            if project["state"] in {"PAUSED", "ARCHIVED"}:
                raise EncoreError("resume the project before adjusting its procedure")
            record = self._exception(directory, project, rule, reason, scope, operator, statement, independence_impact, reliability_impact)
            self._save(directory, project, "PROCEDURE_EXCEPTION_RECORDED", {"id": record["id"], "rule": rule, "scope": scope})
            return record

    def prepare_summary(self, identity, operator, statement, organizer=None, execute=False):
        if organizer is not None and organizer not in ROLES:
            raise EncoreError("choose Carbon or GPT as the organizer")
        with self.store.lock(identity) as directory:
            project = self.store.load(directory)
            preview = self._execution_required(project, execute)
            if preview:
                return preview
            allowed = {"CROSS_REVIEW", "WAITING_FOR_HUMAN_DECISION", "RESEARCH_SYNTHESIS"}
            if project["state"] == "INDEPENDENT_RESEARCH" and any(e["rule"] == "cross-review" and e["scope"] == "project" for e in project["exceptions"]):
                allowed.add("INDEPENDENT_RESEARCH")
            if project["state"] not in allowed:
                raise EncoreError("research synthesis requires released reviews or a recorded whole-review exception")
            self._available_for_new_batch(project)
            has_reviews = any(b["stage"] == "Cross Review" and b["status"] == "RELEASED" for b in project["batches"])
            has_exception = any(e["rule"] == "cross-review" and e["scope"] == "project" for e in project["exceptions"])
            if not has_reviews and not has_exception:
                raise EncoreError("complete reciprocal cross review or record the human's project-wide exception first")
            reference = self._instruction(project, operator, statement, "designate-summary-organizer")
            move(project, "RESEARCH_SYNTHESIS")
            project["summary"] = None
            project["organizer"] = organizer
            if organizer is None:
                self._save(directory, project, "ORGANIZER_REQUIRED")
                return deepcopy(project)
            project["organizer"] = organizer
            self._plan(project, "Research Synthesis", [organizer], statement, reference)
            self._save(directory, project, "SYNTHESIS_PLANNED", {"organizer": organizer})
            return deepcopy(self._run(directory, project, execute))

    def human_review(self, identity, operator, statement):
        with self.store.lock(identity) as directory:
            project = self.store.load(directory)
            batch = self._batch(project)
            if (project["state"] != "RESEARCH_SYNTHESIS" or not project["summary"] or not batch
                    or batch["stage"] != "Research Synthesis" or batch["status"] != "COMPLETED"):
                raise EncoreError("the designated organizer's research synthesis is not ready")
            self._instruction(project, operator, statement, "human-review")
            if self._platforms(directory, project) is None:
                return deepcopy(project)
            move(project, "HUMAN_REVIEW")
            self._save(directory, project, "HUMAN_REVIEW_STARTED", {"summary": project["summary"], "exceptions": [e["path"] for e in project["exceptions"]]})
            return deepcopy(project)

    def question(self, identity, agent, operator, statement, execute=False):
        if agent not in ROLES:
            raise EncoreError("unknown Agent")
        with self.store.lock(identity) as directory:
            project = self.store.load(directory)
            preview = self._execution_required(project, execute)
            if preview:
                return preview
            if project["state"] != "HUMAN_REVIEW":
                raise EncoreError("questions require human review")
            self._available_for_new_batch(project)
            reference = self._instruction(project, operator, statement, "human-question")
            self._plan(project, "Human Review", [agent], statement, reference)
            self._save(directory, project, "QUESTION_PLANNED")
            return deepcopy(self._run(directory, project, execute))

    def decision(self, identity, choice, reason, operator, statement):
        if choice not in DECISIONS or not reason:
            raise EncoreError("a supported human choice and reason are required")
        with self.store.lock(identity) as directory:
            project = self.store.load(directory)
            if project["state"] != "HUMAN_REVIEW":
                raise EncoreError("a final decision requires human review")
            self._available_for_new_batch(project)
            reference = self._instruction(project, operator, statement, "human-decision")
            record = {"choice": choice, "reason": reason, "human": operator, "instruction_reference": reference, "time": now()}
            record["path"] = f"output/decisions/decision.v{len(project['decisions']) + 1}.md"
            write_new(directory / record["path"], self._document("human-decision-record", project, record))
            project["decisions"].append(record)
            if choice == "DEFER":
                self._pause(directory, project, reason, "human")
            else:
                move(project, DECISIONS[choice])
                self._save(directory, project, "HUMAN_DECISION_RECORDED", {"choice": choice})
            return deepcopy(project)

    def pause(self, identity, operator, statement):
        with self.store.lock(identity) as directory:
            project = self.store.load(directory)
            if project["state"] in {"PAUSED", "ADOPTED", "REJECTED", "ARCHIVED"}:
                raise EncoreError("project is paused or terminal")
            self._instruction(project, operator, statement, "pause")
            self._pause(directory, project, statement, "human")
            return deepcopy(project)

    def resume(self, identity, operator, statement, confirm_stopped=()):
        with self.store.lock(identity) as directory:
            project = self.store.load(directory)
            if project["state"] == "ARCHIVED":
                raise EncoreError("archived projects cannot restart")
            for task in project["tasks"].values():
                if task["status"] == "RUNNING":
                    if task["task_id"] not in confirm_stopped:
                        raise EncoreError(f"confirm that {task['task_id']} stopped before retrying")
                    task["status"] = "INTERRUPTED"
                    task.pop("pid", None)
            self._instruction(project, operator, statement, "resume")
            if self._platforms(directory, project) is None:
                return deepcopy(project)
            if project["state"] == "PAUSED":
                project["state"] = project.pop("pause")["state"]
            self._save(directory, project, "PROJECT_RESUMED")
            return deepcopy(project)

    def _visible(self, project, agent):
        if agent not in ROLES:
            raise EncoreError("unknown Agent")
        paths = {"shared/research-brief.md", *project["baseline"]}
        for report in project["reports"]:
            if report["agent"] == agent or report["released"]:
                paths.update([report["path"], *report["artifacts"]])
        return paths

    def material(self, identity, agent, path):
        with self.store.lock(identity) as directory:
            project = self.store.load(directory)
            target = inside(directory, path)
            if target.relative_to(directory).as_posix() not in self._visible(project, agent):
                self._save(directory, project, "MATERIAL_ACCESS_DENIED", {"agent": agent, "path": path})
                raise EncoreError("material has not been released to this Agent")
            return target.read_bytes()

    def archive(self, identity, operator, statement):
        with self.store.lock(identity) as directory:
            project = self.store.load(directory)
            if project["state"] not in {"ADOPTED", "REJECTED", "PAUSED"}:
                raise EncoreError("a human outcome or pause is required before archive")
            self._instruction(project, operator, statement, "archive")
            project["state"] = "ARCHIVED"
            self._save(directory, project, "PROJECT_ARCHIVED")
            return deepcopy(project)

    def export(self, identity, output, operator, statement, agent=None):
        with self.store.lock(identity) as directory:
            project = self.store.load(directory)
            self._instruction(project, operator, statement, "export")
            output = Path(output).resolve()
            if output.is_relative_to(directory):
                raise EncoreError("export must be outside the project directory")
            paths = [inside(directory, p) for p in sorted(self._visible(project, agent))] if agent else [p for p in directory.rglob("*") if p.is_file() and p.name != ".lock"]
            output.parent.mkdir(parents=True, exist_ok=True)
            with ZipFile(output, "x", ZIP_DEFLATED) as archive:
                for path in paths:
                    if not path.resolve().is_relative_to(directory):
                        raise EncoreError("export contains an out-of-project linked file")
                    archive.write(path, path.relative_to(directory).as_posix())
            self._save(directory, project, "PROJECT_EXPORTED", {"view": agent or "HUMAN_FULL_PROJECT", "files": len(paths)})
            return {"path": str(output), "files": len(paths), "view": agent or "HUMAN_FULL_PROJECT"}
