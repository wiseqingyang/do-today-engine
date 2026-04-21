from pathlib import Path
from tempfile import NamedTemporaryFile

import yaml

from dotoday.models import TaskRecord


class RevisionConflictError(RuntimeError):
    pass


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def write_yaml(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", encoding="utf-8", delete=False, dir=path.parent) as handle:
        yaml.safe_dump(payload, handle, allow_unicode=True, sort_keys=False)
        temp_path = Path(handle.name)
    temp_path.replace(path)


def load_task(path: Path) -> TaskRecord:
    return TaskRecord.from_dict(load_yaml(path))


def save_task(path: Path, task: TaskRecord, expected_revision: int) -> None:
    current_revision = 0
    if path.exists():
        current_revision = load_yaml(path).get("revision", 0)
    if current_revision != expected_revision:
        raise RevisionConflictError(f"expected revision {expected_revision}, found {current_revision}")
    task.revision = expected_revision + 1
    write_yaml(path, task.to_dict())
