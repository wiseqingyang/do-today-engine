from dotoday.models import TaskRecord


def candidate_score(task: TaskRecord) -> int:
    priority_bonus = {"high": 30, "medium": 15, "low": 0}.get(task.priority, 0)
    recovery_bonus = 20 if task.recovery.ready_to_resume and task.recovery.next_action else 0
    duration_penalty = task.estimate_minutes // 30
    urgency = int(task.scheduling.get("urgency_score", 0)) * 10
    importance = int(task.scheduling.get("importance_score", 0)) * 5
    return urgency + importance + priority_bonus + recovery_bonus - duration_penalty


def build_today_plan(tasks: list[TaskRecord], date_str: str, available_minutes: int = 480) -> dict:
    candidates = [
        task
        for task in tasks
        if task.status == "active" or task.scheduling.get("today_candidate", False)
    ]
    candidates = [task for task in candidates if task.status not in {"blocked", "waiting", "done", "cancelled"}]
    ordered = sorted(candidates, key=candidate_score, reverse=True)

    planned_minutes = 0
    blocks = []
    source_revisions = {}
    for index, task in enumerate(ordered, start=1):
        if planned_minutes + task.estimate_minutes > available_minutes:
            continue
        planned_minutes += task.estimate_minutes
        source_revisions[task.id] = task.revision
        blocks.append(
            {
                "order": index,
                "task_id": task.id,
                "objective": task.recovery.next_action or task.title,
                "planned_minutes": task.estimate_minutes,
                "start_hint": "morning" if index == 1 else "afternoon",
                "success_checkpoint": task.recovery.next_action or f"Make progress on {task.title}",
                "interruption_policy": "Update recovery.next_action before switching context",
            }
        )

    return {
        "date": date_str,
        "plan_status": "draft",
        "source_revisions": source_revisions,
        "blocks": blocks,
        "buffer": {"planned_minutes": max(available_minutes - planned_minutes, 0)},
    }


def plan_is_stale(plan: dict, latest_revisions: dict[str, int]) -> bool:
    for task_id, plan_revision in plan.get("source_revisions", {}).items():
        if latest_revisions.get(task_id) != plan_revision:
            return True
    return False
