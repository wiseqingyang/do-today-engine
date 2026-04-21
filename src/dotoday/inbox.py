import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from dotoday.models import RecoveryState, TaskRecord
from dotoday.storage import load_yaml, write_yaml


@dataclass
class TriageResult:
    created_tasks: list[str]
    skipped_lines: list[str]


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "untitled-task"


def parse_capture_line(line: str) -> tuple[str, dict]:
    body = line.removeprefix("- [ ] ").strip()
    pieces = [piece.strip() for piece in body.split("|")]
    title = pieces[0]
    metadata: dict[str, str] = {}
    for piece in pieces[1:]:
        if "=" in piece:
            key, value = piece.split("=", 1)
            metadata[key.strip()] = value.strip()
    return title, metadata


def ensure_project(root: Path, slug: str) -> None:
    project_dir = root / "projects" / slug
    project_dir.mkdir(parents=True, exist_ok=True)
    (project_dir / "tasks").mkdir(exist_ok=True)
    (project_dir / "logs").mkdir(exist_ok=True)
    project_path = project_dir / "project.yaml"
    if not project_path.exists():
        write_yaml(
            project_path,
            {
                "slug": slug,
                "title": slug.replace("-", " ").title(),
                "status": "active",
                "priority": "medium",
                "deadline": None,
                "active_tasks": [],
            },
        )


def triage_inbox(root: Path) -> TriageResult:
    capture_path = root / "inbox" / "capture.md"
    created_tasks: list[str] = []
    skipped_lines: list[str] = []
    remaining: list[str] = []

    for raw_line in capture_path.read_text(encoding="utf-8").splitlines():
        if not raw_line.strip():
            continue
        title, metadata = parse_capture_line(raw_line)
        project_slug = metadata.get("project")
        if not project_slug:
            skipped_lines.append(raw_line)
            remaining.append(raw_line)
            continue

        ensure_project(root, project_slug)
        task_id = f"task-{slugify(title)}"
        now = datetime.now().astimezone().isoformat(timespec="seconds")
        task = TaskRecord(
            id=task_id,
            title=title,
            project=project_slug,
            status="active",
            priority=metadata.get("priority", "medium"),
            deadline=metadata.get("deadline"),
            energy="medium",
            estimate_minutes=int(metadata.get("estimate", "30")),
            blocked_by=[],
            depends_on=[],
            context={"files": [], "links": [], "notes": []},
            recovery=RecoveryState("", f"Start {title.lower()}", True, ""),
            scheduling={"today_candidate": True, "urgency_score": 5, "importance_score": 5},
            owner={"agent": None, "lease_expires_at": None},
            revision=0,
            meta={"created_at": now, "updated_at": now},
        )
        task_path = root / "projects" / project_slug / "tasks" / f"{task_id}.yaml"
        write_yaml(task_path, task.to_dict())

        project_path = root / "projects" / project_slug / "project.yaml"
        project_payload = load_yaml(project_path)
        active_tasks = project_payload.get("active_tasks", [])
        if task_id not in active_tasks:
            active_tasks.append(task_id)
        project_payload["active_tasks"] = active_tasks
        write_yaml(project_path, project_payload)

        created_tasks.append(task_id)

    capture_path.write_text("\n".join(remaining) + ("\n" if remaining else ""), encoding="utf-8")
    return TriageResult(created_tasks=created_tasks, skipped_lines=skipped_lines)
