"""One authoritative project.json, an operation log, and a simple OS lock."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import tempfile

from .core import EncoreError, now, project_id


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write_new(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".encore-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def redact(text):
    for key, value in os.environ.items():
        if re.search(r"TOKEN|API.?KEY|SECRET|PASSWORD", key, re.I) and len(value) >= 8:
            text = text.replace(value, "[REDACTED]")
    text = re.sub(r"(?i)(bearer\s+)[A-Za-z0-9._~+/-]+", r"\1[REDACTED]", text)
    text = re.sub(r"\bsk-[A-Za-z0-9_-]{12,}", "[REDACTED]", text)
    return re.sub(r"""(?i)((?:api[_-]?key|access[_-]?token|authorization|password|secret)[\s"'\x3a=]+)[^\s,;}"']+""", r"\1[REDACTED]", text)


def scrub(value):
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, dict):
        return {key: "[REDACTED]" if re.fullmatch(r"api[_-]?key|access[_-]?token|password|secret", key, re.I) else scrub(item) for key, item in value.items()}
    if isinstance(value, list):
        return [scrub(item) for item in value]
    return value


class ProjectStore:
    def __init__(self, root):
        self.root = Path(root).resolve()

    def directory(self, identity):
        return self.root / project_id(identity)

    @contextmanager
    def lock(self, identity, create=False):
        directory = self.directory(identity)
        if create:
            directory.mkdir(parents=True, exist_ok=False)
        elif not directory.is_dir():
            raise EncoreError("project does not exist")
        with (directory / ".lock").open("a+b") as stream:
            if stream.tell() == 0:
                stream.write(b"0")
                stream.flush()
            stream.seek(0)
            try:
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                raise EncoreError("project is busy; no duplicate operation was started") from exc
            try:
                yield directory
            finally:
                stream.seek(0)
                if os.name == "nt":
                    msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(stream.fileno(), fcntl.LOCK_UN)

    def load(self, directory):
        project = read_json(directory / "project.json")
        if project.get("encore_version") != "0.4.1":
            raise EncoreError("this runner opens v0.4.1 projects only; existing data is not migrated")
        return project

    def commit(self, directory, project, event_type, details=None):
        project["updated_at"] = now()
        atomic_json(directory / "project.json", project)
        # This log is for inspection, never a state reconstruction source.
        event = {"time": now(), "type": event_type, "state": project["state"], "details": scrub(details or {})}
        log = directory / "events.jsonl"
        if log.exists() and log.stat().st_size:
            with log.open("rb") as stream:
                stream.seek(-1, os.SEEK_END)
                needs_separator = stream.read(1) != b"\n"
        else:
            needs_separator = False
        with log.open("a", encoding="utf-8", newline="\n") as stream:
            if needs_separator:
                stream.write("\n")
            stream.write(json.dumps(event, ensure_ascii=False) + "\n")

    def events(self, directory):
        path = directory / "events.jsonl"
        if not path.exists():
            return []
        events = []
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue  # interrupted log text cannot change project state
        return events
