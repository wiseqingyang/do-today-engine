import tempfile
import unittest
from pathlib import Path

from dotoday.models import RecoveryState, TaskRecord
from dotoday.storage import RevisionConflictError, load_task, save_task


class TaskStorageTests(unittest.TestCase):
    def test_save_task_increments_revision(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "task.yaml"
            task = TaskRecord(
                id="task-1",
                title="Draft plan",
                project="work-ai-agent",
                status="active",
                priority="high",
                deadline="2026-04-25",
                energy="deep",
                estimate_minutes=90,
                blocked_by=[],
                depends_on=[],
                context={"files": [], "links": [], "notes": []},
                recovery=RecoveryState("", "Write outline", True, ""),
                scheduling={"today_candidate": True, "urgency_score": 8, "importance_score": 9},
                owner={"agent": "codex", "lease_expires_at": "2026-04-20T15:00:00+08:00"},
                revision=0,
                meta={"created_at": "2026-04-20T09:00:00+08:00", "updated_at": "2026-04-20T09:00:00+08:00"},
            )

            save_task(path, task, expected_revision=0)
            persisted = load_task(path)
            self.assertEqual(persisted.revision, 1)

    def test_save_task_raises_on_revision_conflict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "task.yaml"
            first = TaskRecord.example()
            save_task(path, first, expected_revision=0)

            stale_copy = load_task(path)
            fresh_copy = load_task(path)
            fresh_copy.recovery.next_action = "Use latest value"
            save_task(path, fresh_copy, expected_revision=1)

            stale_copy.recovery.next_action = "This should conflict"
            with self.assertRaises(RevisionConflictError):
                save_task(path, stale_copy, expected_revision=1)


if __name__ == "__main__":
    unittest.main()
