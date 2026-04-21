from dataclasses import asdict, dataclass


@dataclass
class RecoveryState:
    last_checkpoint: str
    next_action: str
    ready_to_resume: bool
    handoff_note: str


@dataclass
class TaskRecord:
    id: str
    title: str
    project: str
    status: str
    priority: str
    deadline: str | None
    energy: str
    estimate_minutes: int
    blocked_by: list[str]
    depends_on: list[str]
    context: dict
    recovery: RecoveryState
    scheduling: dict
    owner: dict
    revision: int
    meta: dict

    def to_dict(self) -> dict:
        payload = asdict(self)
        payload["recovery"] = asdict(self.recovery)
        return payload

    @classmethod
    def from_dict(cls, payload: dict) -> "TaskRecord":
        return cls(
            id=payload["id"],
            title=payload["title"],
            project=payload["project"],
            status=payload["status"],
            priority=payload["priority"],
            deadline=payload.get("deadline"),
            energy=payload["energy"],
            estimate_minutes=payload["estimate_minutes"],
            blocked_by=payload.get("blocked_by", []),
            depends_on=payload.get("depends_on", []),
            context=payload.get("context", {"files": [], "links": [], "notes": []}),
            recovery=RecoveryState(**payload["recovery"]),
            scheduling=payload.get("scheduling", {}),
            owner=payload.get("owner", {"agent": None, "lease_expires_at": None}),
            revision=payload.get("revision", 0),
            meta=payload.get("meta", {}),
        )

    @classmethod
    def example(cls) -> "TaskRecord":
        return cls(
            id="task-1",
            title="Example Task",
            project="work-ai-agent",
            status="active",
            priority="high",
            deadline="2026-04-25",
            energy="deep",
            estimate_minutes=60,
            blocked_by=[],
            depends_on=[],
            context={"files": [], "links": [], "notes": []},
            recovery=RecoveryState("", "Do the next thing", True, ""),
            scheduling={"today_candidate": True, "urgency_score": 8, "importance_score": 9},
            owner={"agent": "codex", "lease_expires_at": "2026-04-20T15:00:00+08:00"},
            revision=0,
            meta={"created_at": "2026-04-20T09:00:00+08:00", "updated_at": "2026-04-20T09:00:00+08:00"},
        )
