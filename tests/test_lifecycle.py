import tempfile
import unittest
from pathlib import Path

from dotoday.lifecycle import pause_task, resume_task
from dotoday.models import TaskRecord
from dotoday.planner import plan_is_stale
from dotoday.storage import save_task


class LifecycleTests(unittest.TestCase):
    def test_pause_resume_and_stale_detection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            task_path = root / "task.yaml"
            task = TaskRecord.example()
            save_task(task_path, task, expected_revision=0)

            paused = pause_task(
                task_path,
                expected_revision=1,
                checkpoint="Draft outline completed",
                next_action="Write the first section",
                agent_name="codex",
            )
            self.assertEqual(paused.status, "paused")
            self.assertEqual(paused.recovery.next_action, "Write the first section")

            resumed = resume_task(
                task_path,
                expected_revision=2,
                agent_name="claude",
                lease_expires_at="2026-04-20T16:00:00+08:00",
            )
            self.assertEqual(resumed.status, "active")
            self.assertEqual(resumed.owner["agent"], "claude")

            plan = {
                "source_revisions": {
                    resumed.id: 2,
                }
            }
            latest = {
                resumed.id: resumed.revision,
            }
            self.assertTrue(plan_is_stale(plan, latest))


if __name__ == "__main__":
    unittest.main()
