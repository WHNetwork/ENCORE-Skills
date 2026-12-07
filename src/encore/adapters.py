"""Host-specific native execution and synthetic adapters. No shell=True."""
from abc import ABC, abstractmethod
from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess

from .core import EncoreError, ROLES, SKILL, inside
from .storage import redact, write_new

RESULT_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "task_id": {"type": "string"}, "project_id": {"type": "string"},
        "agent": {"type": "string"}, "platform": {"type": "string"},
        "stage": {"type": "string"}, "round": {"type": "integer"},
        "document_type": {"type": "string"}, "report": {"type": "string"},
        "model": {"type": "string"}, "model_version": {"type": "string"},
        "artifacts": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                        "properties": {"path": {"type": "string"}, "kind": {"type": "string"}}, "required": ["path", "kind"]}},
        "skill_invocations": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                        "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    },
}
RESULT_SCHEMA["required"] = list(RESULT_SCHEMA["properties"])
PROGRESS_FIELDS = ("new_evidence", "plan_changes", "resolved", "unresolved", "next_plan")
RESULT_SCHEMA["properties"]["progress"] = {"anyOf": [
    {"type": "object", "additionalProperties": False, "properties": {k: {"type": "string"} for k in PROGRESS_FIELDS}, "required": list(PROGRESS_FIELDS)},
    {"type": "null"}]}
RESULT_SCHEMA["required"].append("progress")


def validate_result(task, result, workspace):
    if not isinstance(result, dict):
        raise EncoreError("result must be a JSON object")
    for field in ("task_id", "project_id", "agent", "platform", "stage", "round", "document_type"):
        if result.get(field) != task[field]:
            raise EncoreError(f"result {field} does not match its task")
    if ROLES.get(result["agent"]) != result["platform"]:
        raise EncoreError("role/platform binding cannot change")
    if not isinstance(result.get("report"), str) or not result["report"].strip().startswith("# "):
        raise EncoreError("report must be nonempty Markdown with a heading")
    if not any(line.strip().startswith("| 文档类型 | " + task["document_type"] + " |") for line in result["report"].splitlines()):
        raise EncoreError("report must use the supplied ENCORE document template")
    if task["stage"] in {"Follow-up Research", "Joint Exploration"}:
        progress = result.get("progress")
        if not isinstance(progress, dict) or any(not isinstance(progress.get(k), str) or not progress[k].strip() for k in PROGRESS_FIELDS):
            raise EncoreError("follow-up/joint result needs all five actual progress fields")
    if "decision" in result or "human_decision" in result:
        raise EncoreError("Agent result cannot submit the human decision")
    for field in ("artifacts", "skill_invocations"):
        if not isinstance(result.get(field), list):
            raise EncoreError(f"{field} must list actual output files")
        for artifact in result[field]:
            if not isinstance(artifact, dict) or not isinstance(artifact.get("path"), str):
                raise EncoreError("artifact requires a relative path")
            path = inside(workspace, artifact["path"])
            if not path.is_file():
                raise EncoreError(f"missing output file: {artifact['path']}")
    return result


def terminate_tree(process):
    if process.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True, timeout=15, shell=False)
    else:
        try:
            os.killpg(process.pid, signal.SIGTERM)
            process.wait(timeout=2)
        except (ProcessLookupError, subprocess.TimeoutExpired):
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


def run_process(argv, prompt, workspace, timeout, started=None, owner=None):
    kwargs = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    process = subprocess.Popen(argv, cwd=workspace, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", shell=False, **kwargs)
    if owner is not None:
        owner.process = process
    try:
        if started:
            started(process.pid)
        stdout, stderr = process.communicate(prompt, timeout=timeout)
        status = "COMPLETED" if process.returncode == 0 else "FAILED"
    except (subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
        terminate_tree(process)
        stdout, stderr = process.communicate()
        status = "INTERRUPTED" if isinstance(exc, KeyboardInterrupt) else "TIMED_OUT"
    finally:
        if process.poll() is None:
            terminate_tree(process)
        if owner is not None:
            owner.process = None
    write_new(Path(workspace) / "stdout.log", redact(stdout))
    write_new(Path(workspace) / "stderr.log", redact(stderr))
    return {"status": status, "returncode": process.returncode, "stdout": stdout, "stderr": stderr}


class BaseAdapter(ABC):
    def __init__(self, agent):
        self.agent, self.platform = agent, ROLES[agent]
        self.last_status = "IDLE"
        self.process = None

    @abstractmethod
    def detect(self):
        pass

    def capability_check(self):
        return self.detect()

    def prepare_workspace(self, task, workspace):
        Path(workspace).mkdir(parents=True, exist_ok=True)
        return Path(workspace)

    @abstractmethod
    def submit_task(self, task, workspace, prompt, timeout, execute=False, started=None):
        pass

    def collect_result(self, task, workspace):
        path = Path(workspace) / "result.json"
        if not path.is_file():
            raise EncoreError("no result.json returned; stdout alone is not a formal submission")
        return self.validate_result(task, json.loads(path.read_text(encoding="utf-8-sig")), workspace)

    def validate_result(self, task, result, workspace):
        return validate_result(task, result, workspace)

    def get_status(self):
        return self.last_status

    def terminate(self):
        if self.process is not None:
            terminate_tree(self.process)
        self.last_status = "INTERRUPTED"


class NativeAdapter(BaseAdapter):
    command = ""
    required_flags = ()

    def __init__(self, agent, executable=None):
        super().__init__(agent)
        self.executable = executable

    def candidates(self):
        return [self.executable] if self.executable else [shutil.which(self.command)]

    def detect(self):
        executable = next((str(Path(p)) for p in self.candidates() if p and Path(p).is_file()), None)
        result = {"platform": self.platform, "agent": self.agent, "available": False, "programmatic": False,
                  "adapter": "native", "executable": executable, "isolation": "PROCEDURAL",
                  "authentication": "NOT_TESTED", "execution": "NOT_TESTED"}
        if not executable:
            return {**result, "reason": "native Agent CLI was not found; an editor/app is not an Agent CLI"}
        if os.name == "nt" and Path(executable).suffix.lower() not in {".exe", ".com"}:
            return {**result, "reason": "configure a native executable; shell launchers are not executed"}
        try:
            version = subprocess.run([executable, "--version"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10, shell=False)
            help_result = subprocess.run(self.help_argv(executable), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10, shell=False)
            help_text = help_result.stdout + help_result.stderr
            supported = version.returncode == help_result.returncode == 0 and all(flag in help_text for flag in self.required_flags)
            return {**result, "available": supported, "programmatic": supported,
                    "version": version.stdout.strip(), "reason": "required local help flags verified" if supported else "local help does not confirm required Agent execution flags",
                    "help": redact(help_text), "probe_stderr": redact(version.stderr)}
        except (OSError, subprocess.TimeoutExpired) as exc:
            return {**result, "reason": f"capability probe failed: {type(exc).__name__}"}

    def help_argv(self, executable):
        return [executable, "--help"]

    def submit_task(self, task, workspace, prompt, timeout, execute=False, started=None):
        if not execute:
            return {"status": "EXECUTION_REQUIRED", "reason": "pass --execute to confirm real AI execution"}
        capability = self.detect()
        if not capability["programmatic"]:
            raise EncoreError(capability["reason"])
        argv, input_text = self.command_for(capability["executable"], workspace, prompt)
        self.last_status = "RUNNING"
        try:
            result = run_process(argv, input_text, workspace, timeout, started, owner=self)
        except OSError:
            self.last_status = "FAILED"
            raise
        self.last_status = result["status"]
        if result["status"] == "COMPLETED":
            try:
                self.extract_result(workspace, result["stdout"])
            except (OSError, ValueError, TypeError):
                self.last_status = "FAILED"
                raise
        return {k: v for k, v in result.items() if k not in {"stdout", "stderr"}}

    @abstractmethod
    def command_for(self, executable, workspace, prompt):
        pass

    @abstractmethod
    def extract_result(self, workspace, stdout):
        pass


class CodexAdapter(NativeAdapter):
    command = "codex"
    required_flags = ("--cd", "--output-last-message", "--output-schema", "--json", "--sandbox", "--ephemeral")

    def __init__(self, executable=None):
        super().__init__("GPT", executable or os.environ.get("ENCORE_CODEX_BIN"))

    def candidates(self):
        return super().candidates() if self.executable else super().candidates() + [Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/OpenAI/Codex/bin/codex.exe"]

    def help_argv(self, executable):
        return [executable, "exec", "--help"]

    def command_for(self, executable, workspace, prompt):
        return ([executable, "-a", "never", "exec", "--cd", str(Path(workspace).resolve()), "--skip-git-repo-check",
                 "--sandbox", "workspace-write", "--ephemeral", "--json", "--output-schema", "result-schema.json",
                 "--output-last-message", "result.json", "-"], prompt)

    def extract_result(self, workspace, stdout):
        # Codex writes the schema-constrained final response via -o.
        if not (Path(workspace) / "result.json").is_file():
            raise EncoreError("Codex exited without its final structured result")


class AntigravityAdapter(NativeAdapter):
    command = "agy"
    required_flags = ("-p", "--output-format", "--json-schema", "--sandbox")

    def __init__(self, executable=None):
        super().__init__("Carbon", executable or os.environ.get("ENCORE_ANTIGRAVITY_BIN"))

    def candidates(self):
        return super().candidates() if self.executable else [Path(os.environ.get("LOCALAPPDATA", "")) / "agy/bin/agy.exe", *super().candidates(), Path.home() / ".local/bin/agy"]

    def command_for(self, executable, workspace, prompt):
        # Each task is one headless process. cwd is set by subprocess.
        return ([executable, "-p", prompt, "--output-format", "json", "--json-schema", "result-schema.json", "--sandbox"], "")

    def extract_result(self, workspace, stdout):
        try:
            envelope = json.loads(stdout)
        except json.JSONDecodeError as exc:
            raise EncoreError("Antigravity returned invalid JSON") from exc
        if not isinstance(envelope, dict) or envelope.get("status") != "SUCCESS":
            raise EncoreError("Antigravity failed: " + str(envelope.get("error", envelope.get("status"))) if isinstance(envelope, dict) else "Antigravity envelope must be an object")
        try:
            result = json.loads(envelope.get("response", ""))
        except (json.JSONDecodeError, TypeError) as exc:
            raise EncoreError("Antigravity response is not an ENCORE result object") from exc
        if not isinstance(result, dict):
            raise EncoreError("Antigravity response must be a JSON object")
        path = Path(workspace) / "result.json"
        if path.exists():
            if json.loads(path.read_text(encoding="utf-8-sig")) != result:
                raise EncoreError("result.json differs from the Antigravity response")
        else:
            write_new(path, json.dumps(result, ensure_ascii=False))


class MockAdapter(BaseAdapter):
    """Synthetic report generator; never claims a real platform or research run."""
    def __init__(self, agent, available=True, failure=None, model="SYNTHETIC-MOCK"):
        super().__init__(agent)
        self.available, self.failure, self.model = available, failure, model
        self.calls = []

    def detect(self):
        return {"platform": self.platform, "agent": self.agent, "available": self.available,
                "programmatic": self.available, "adapter": "mock", "isolation": "PROCEDURAL", "synthetic": True}

    def submit_task(self, task, workspace, prompt, timeout, execute=False, started=None):
        self.calls.append(deepcopy(task))
        if self.failure:
            self.last_status = self.failure
            return {"status": self.failure, "returncode": -1}
        report = (SKILL / "templates" / (task["document_type"] + ".md")).read_text(encoding="utf-8")
        report += "\n\n## SYNTHETIC MOCK\n\nNo real research, model call or scientific result.\n"
        if task["stage"] == "Joint Exploration":
            report += "\nJOINT_EXPLORATION — actual contributions are synthetic.\n"
        result = {key: task[key] for key in ("task_id", "project_id", "agent", "platform", "stage", "round", "document_type")}
        result.update({"report": report, "model": self.model, "model_version": "synthetic", "artifacts": [], "skill_invocations": [],
                       "progress": {key: "SYNTHETIC: no actual research was performed" for key in PROGRESS_FIELDS}})
        write_new(Path(workspace) / "result.json", json.dumps(result, ensure_ascii=False))
        write_new(Path(workspace) / "stdout.log", "SYNTHETIC MOCK; no real CLI called.\n")
        write_new(Path(workspace) / "stderr.log", "")
        self.last_status = "COMPLETED"
        return {"status": "COMPLETED", "returncode": 0}
