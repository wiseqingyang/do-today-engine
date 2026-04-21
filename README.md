# DoToday

Local-first task orchestration for AI agents.

## Quickstart

```bash
python3 -m dotoday.cli init --root ./dotoday-data
python3 -m dotoday.cli capture --root ./dotoday-data --line "Draft pricing memo | project=work-ai-agent | deadline=2026-04-25 | priority=high | estimate=90"
python3 -m dotoday.cli triage --root ./dotoday-data
python3 -m dotoday.cli today --root ./dotoday-data --date 2026-04-20 --minutes 180
```

## Task file rules

- Every started task must keep `recovery.next_action` populated.
- Every write must supply the current `revision`.
- A valid `today` plan is disposable; regenerate it after task changes.

## Supported commands

- `init`
- `capture`
- `triage`
- `today`
- `pause`
- `resume`
- `done`
