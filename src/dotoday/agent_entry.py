from pathlib import Path

from dotoday.planner import build_today_plan
from dotoday.storage import load_task, write_yaml


def is_today_query(query: str) -> bool:
    normalized = query.strip().lower()
    if "today" in normalized:
        return True
    if "今天" in normalized and any(keyword in normalized for keyword in ("做什么", "安排", "计划")):
        return True
    return False


def build_today_plan_for_root(root: Path, date_str: str, minutes: int) -> tuple[dict, Path]:
    task_paths = sorted((root / "projects").glob("*/*/*.yaml"))
    tasks = [load_task(path) for path in task_paths if path.parent.name == "tasks"]
    plan = build_today_plan(tasks, date_str=date_str, available_minutes=minutes)
    plan_path = root / "today" / f"{date_str}.yaml"
    write_yaml(plan_path, plan)
    return plan, plan_path


def handle_query(root: Path, date_str: str, minutes: int, query: str) -> tuple[int, str]:
    if not is_today_query(query):
        return (
            1,
            "intent: unknown\nmessage: unsupported query in v1; try asking 'today plan' or '今天做什么'",
        )

    plan, plan_path = build_today_plan_for_root(root, date_str, minutes)
    lines = [
        "intent: today_plan",
        f"date: {date_str}",
        f"today_plan_file: {plan_path}",
    ]
    for block in plan.get("blocks", []):
        lines.append(
            f"{block['order']}. {block['task_id']} | {block['objective']} | {block['planned_minutes']}m"
        )
    if not plan.get("blocks"):
        lines.append("no_actionable_tasks: true")
    lines.append(f"buffer_minutes: {plan.get('buffer', {}).get('planned_minutes', 0)}")
    return 0, "\n".join(lines)
