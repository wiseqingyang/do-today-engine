import unittest

from dotoday.models import RecoveryState, TaskRecord
from dotoday.planner import build_today_plan


class TodayPlannerTests(unittest.TestCase):
    def test_build_today_plan_sorts_resumable_tasks_first(self) -> None:
        tasks = [
            TaskRecord(
                id="task-a",
                title="Low urgency",
                project="p1",
                status="active",
                priority="medium",
                deadline="2026-04-28",
                energy="medium",
                estimate_minutes=30,
                blocked_by=[],
                depends_on=[],
                context={"files": [], "links": [], "notes": []},
                recovery=RecoveryState("", "", False, ""),
                scheduling={"today_candidate": True, "urgency_score": 2, "importance_score": 4},
                owner={"agent": None, "lease_expires_at": None},
                revision=1,
                meta={},
            ),
            TaskRecord(
                id="task-b",
                title="High urgency with recovery",
                project="p1",
                status="active",
                priority="high",
                deadline="2026-04-21",
                energy="deep",
                estimate_minutes=60,
                blocked_by=[],
                depends_on=[],
                context={"files": [], "links": [], "notes": []},
                recovery=RecoveryState("outline done", "write first draft", True, ""),
                scheduling={"today_candidate": True, "urgency_score": 9, "importance_score": 8},
                owner={"agent": None, "lease_expires_at": None},
                revision=3,
                meta={},
            ),
        ]

        plan = build_today_plan(tasks, date_str="2026-04-20", available_minutes=180)

        self.assertEqual(plan["blocks"][0]["task_id"], "task-b")
        self.assertEqual(plan["buffer"]["planned_minutes"], 90)


if __name__ == "__main__":
    unittest.main()
