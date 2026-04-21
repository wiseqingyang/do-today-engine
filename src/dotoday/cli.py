import argparse
from pathlib import Path

import yaml

from dotoday.agent_entry import handle_query
from dotoday.bootstrap import bootstrap_workspace
from dotoday.inbox import triage_inbox
from dotoday.lifecycle import complete_task, pause_task, resume_task
from dotoday.planner import build_today_plan
from dotoday.storage import load_task, write_yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_ROOT = REPO_ROOT.parent / "do-today-data"
ROOT_COMMANDS = {"init", "capture", "triage", "today", "ask"}


def resolve_data_root(root: Path | None) -> Path:
    if root is None:
        return DEFAULT_DATA_ROOT
    return root.expanduser()


def path_is_within(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def validate_data_root(parser: argparse.ArgumentParser, root: Path) -> None:
    if path_is_within(root, REPO_ROOT):
        parser.error(
            f"data root must be outside engine repository: {root}\n"
            f"recommended: {DEFAULT_DATA_ROOT}"
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="dotoday")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init")
    init_parser.add_argument("--root", type=Path)

    capture_parser = subparsers.add_parser("capture")
    capture_parser.add_argument("--root", type=Path)
    capture_parser.add_argument("--line", required=True)

    triage_parser = subparsers.add_parser("triage")
    triage_parser.add_argument("--root", type=Path)

    today_parser = subparsers.add_parser("today")
    today_parser.add_argument("--root", type=Path)
    today_parser.add_argument("--date", required=True)
    today_parser.add_argument("--minutes", type=int, default=480)

    pause_parser = subparsers.add_parser("pause")
    pause_parser.add_argument("--task-path", type=Path, required=True)
    pause_parser.add_argument("--revision", type=int, required=True)
    pause_parser.add_argument("--checkpoint", required=True)
    pause_parser.add_argument("--next-action", required=True)
    pause_parser.add_argument("--agent", required=True)

    resume_parser = subparsers.add_parser("resume")
    resume_parser.add_argument("--task-path", type=Path, required=True)
    resume_parser.add_argument("--revision", type=int, required=True)
    resume_parser.add_argument("--agent", required=True)
    resume_parser.add_argument("--lease-expires-at", required=True)

    done_parser = subparsers.add_parser("done")
    done_parser.add_argument("--task-path", type=Path, required=True)
    done_parser.add_argument("--revision", type=int, required=True)
    done_parser.add_argument("--agent", required=True)

    ask_parser = subparsers.add_parser("ask")
    ask_parser.add_argument("--root", type=Path)
    ask_parser.add_argument("--date", required=True)
    ask_parser.add_argument("--query", required=True)
    ask_parser.add_argument("--minutes", type=int, default=480)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.command in ROOT_COMMANDS:
        args.root = resolve_data_root(getattr(args, "root", None))
        validate_data_root(parser, args.root)
        if not args.root.exists() and args.command != "init":
            parser.error(f"workspace does not exist: {args.root}. run `dotoday init` first.")

    if args.command == "init":
        bootstrap_workspace(args.root)
        print(f"Initialized workspace at {args.root}")
        return 0

    if args.command == "capture":
        capture_path = args.root / "inbox" / "capture.md"
        capture_path.parent.mkdir(parents=True, exist_ok=True)
        existing = capture_path.read_text(encoding="utf-8") if capture_path.exists() else ""
        capture_path.write_text(existing + f"- [ ] {args.line}\n", encoding="utf-8")
        print(f"Captured entry in {capture_path}")
        return 0

    if args.command == "triage":
        result = triage_inbox(args.root)
        print(f"Created {len(result.created_tasks)} task(s)")
        return 0

    if args.command == "today":
        task_paths = sorted((args.root / "projects").glob("*/*/*.yaml"))
        tasks = [load_task(path) for path in task_paths if path.parent.name == "tasks"]
        plan = build_today_plan(tasks, date_str=args.date, available_minutes=args.minutes)
        plan_path = args.root / "today" / f"{args.date}.yaml"
        write_yaml(plan_path, plan)
        print(yaml.safe_dump(plan, allow_unicode=True, sort_keys=False))
        return 0

    if args.command == "pause":
        task = pause_task(args.task_path, args.revision, args.checkpoint, args.next_action, args.agent)
        print(f"Paused {task.id} at revision {task.revision}")
        return 0

    if args.command == "resume":
        task = resume_task(args.task_path, args.revision, args.agent, args.lease_expires_at)
        print(f"Resumed {task.id} at revision {task.revision}")
        return 0

    if args.command == "done":
        task = complete_task(args.task_path, args.revision, args.agent)
        print(f"Completed {task.id} at revision {task.revision}")
        return 0

    if args.command == "ask":
        code, response = handle_query(args.root, args.date, args.minutes, args.query)
        print(response)
        return code

    parser.error(f"unsupported command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
