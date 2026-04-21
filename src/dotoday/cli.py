import argparse
from pathlib import Path

from dotoday.bootstrap import bootstrap_workspace
from dotoday.inbox import triage_inbox


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="dotoday")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init")
    init_parser.add_argument("--root", type=Path, required=True)

    capture_parser = subparsers.add_parser("capture")
    capture_parser.add_argument("--root", type=Path, required=True)
    capture_parser.add_argument("--line", required=True)

    triage_parser = subparsers.add_parser("triage")
    triage_parser.add_argument("--root", type=Path, required=True)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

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

    parser.error(f"unsupported command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
