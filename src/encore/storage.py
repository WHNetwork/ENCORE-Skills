"""Immutable checkpoints + append journal + atomic state view, with OS locks."""
from contextlib import contextmanager
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from uuid import uuid4

from .core import EncoreError, case_id, inside, now


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write_new(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(data if isinstance(data, bytes) else data.encode("utf-8"))
        stream.flush()
        os.fsync(stream.fileno())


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
    return re.sub(r'(?i)((?:api[_-]?key|access[_-]?token|authorization|password|secret)[\s\"\x27:=]+)[^\s,;}\"\x27]+', r'\1[REDACTED]', text)


def scrub(value):
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, dict):
        return {key: "[REDACTED]" if re.fullmatch(r"api[_-]?key|access[_-]?token|password|secret", key, re.I) else scrub(item) for key, item in value.items()}
    if isinstance(value, list):
        return [scrub(item) for item in value]
    return value


class CaseStore:
    def __init__(self, root):
        self.root = Path(root).resolve()

    def directory(self, identity):
        return self.root / case_id(identity)

    @contextmanager
    def lock(self, identity, create=False):
        directory = self.directory(identity)
        if create:
            directory.mkdir(parents=True, exist_ok=False)
        elif not directory.is_dir():
            raise EncoreError("case does not exist")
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
                raise EncoreError("case is busy; no duplicate operation was started") from exc
            try:
                yield directory
            finally:
                stream.seek(0)
                if os.name == "nt":
                    msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(stream.fileno(), fcntl.LOCK_UN)

    def events(self, directory):
        path = directory / "logs/events.jsonl"
        if not path.exists():
            return []
        result = []
        for line in path.read_text(encoding="utf-8").splitlines(keepends=True):
            if not line.endswith("\n"):
                break  # newline is the journal commit boundary
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                raise EncoreError("invalid complete event journal line")
            if not isinstance(event, dict) or event.get("seq") != len(result) + 1:
                raise EncoreError("event journal sequence is inconsistent")
            result.append(event)
        return result

    def load(self, directory):
        events = self.events(directory)
        if not events:
            raise EncoreError("no committed case checkpoint")
        latest = events[-1]
        checkpoint = inside(directory, latest["checkpoint"])
        if digest(checkpoint) != latest["sha256"]:
            raise EncoreError("committed checkpoint checksum mismatch")
        case = read_json(checkpoint)
        # case.json is a disposable view. The journal commit is authoritative.
        try:
            view = read_json(directory / "case.json")
        except (OSError, ValueError):
            view = None
        if view != case:
            atomic_json(directory / "case.json", case)
        return case

    def commit(self, directory, case, event_type, details=None):
        events = self.events(directory)
        seq = len(events) + 1
        case = deepcopy(case)
        case.update({"sequence": seq, "updated_at": now()})
        # A crash can leave an uncommitted checkpoint; keep it and allocate a new name.
        checkpoint_dir = directory / "checkpoints"
        checkpoint_dir.mkdir(exist_ok=True)
        number = max((int(p.stem) for p in checkpoint_dir.glob("*.json") if p.stem.isdigit()), default=0) + 1
        checkpoint = checkpoint_dir / f"{number:08d}.json"
        write_new(checkpoint, json.dumps(case, ensure_ascii=False, indent=2) + "\n")
        event = {"seq": seq, "time": now(), "type": event_type, "state": case["state"],
                 "checkpoint": checkpoint.relative_to(directory).as_posix(), "sha256": digest(checkpoint),
                 "details": scrub(details or {})}
        journal = directory / "logs/events.jsonl"
        journal.parent.mkdir(exist_ok=True)
        if journal.exists():
            raw = journal.read_bytes()
            if raw and not raw.endswith(b"\n"):
                # Preserve incomplete bytes before discarding only the crash tail.
                tail_start = raw.rfind(b"\n") + 1
                write_new(directory / f"logs/interrupted-tail-{seq}-{uuid4().hex[:8]}.bin", raw[tail_start:])
                with journal.open("r+b") as stream:
                    stream.truncate(tail_start)
        with journal.open("ab") as stream:
            stream.write((json.dumps(event, ensure_ascii=False) + "\n").encode("utf-8"))
            stream.flush()
            os.fsync(stream.fileno())
        atomic_json(directory / "case.json", case)
        return case
