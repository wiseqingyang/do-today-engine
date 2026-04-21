from pathlib import Path

from dotoday.storage import load_task, save_task


def pause_task(
    task_path: Path,
    expected_revision: int,
    checkpoint: str,
    next_action: str,
    agent_name: str,
):
    task = load_task(task_path)
    task.status = "paused"
    task.recovery.last_checkpoint = checkpoint
    task.recovery.next_action = next_action
    task.recovery.ready_to_resume = True
    task.owner["agent"] = None
    save_task(task_path, task, expected_revision=expected_revision)
    return load_task(task_path)


def resume_task(task_path: Path, expected_revision: int, agent_name: str, lease_expires_at: str):
    task = load_task(task_path)
    task.status = "active"
    task.owner["agent"] = agent_name
    task.owner["lease_expires_at"] = lease_expires_at
    save_task(task_path, task, expected_revision=expected_revision)
    return load_task(task_path)


def complete_task(task_path: Path, expected_revision: int, agent_name: str):
    task = load_task(task_path)
    task.status = "done"
    task.owner["agent"] = None
    task.recovery.ready_to_resume = False
    save_task(task_path, task, expected_revision=expected_revision)
    return load_task(task_path)
