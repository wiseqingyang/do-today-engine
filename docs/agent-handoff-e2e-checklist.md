# Agent Handoff E2E Checklist (V1)

Purpose: verify cross-agent handoff behavior works end-to-end using local files as source of truth.

## Run

```bash
cd ~/projects/DoToday/do-today-engine
PYTHONPATH=src bash scripts/e2e_handoff_demo.sh ~/projects/DoToday/do-today-data-demo 2026-04-21
```

## Pass Criteria

- `ask` with `今天做什么` returns `intent: today_plan`.
- A task file is created under `projects/*/tasks/*.yaml`.
- `pause` succeeds and increments `revision`.
- `resume` by a different agent succeeds and updates `owner.agent`.
- `done` succeeds and task status becomes `done`.
- Final `ask` returns either no actionable tasks or excludes completed task.
- Script exits with `E2E handoff demo finished successfully.`

## Manual Spot Checks

- Open `today/YYYY-MM-DD.yaml` and verify it is generated.
- Open task file and verify:
  - `status: done`
  - `recovery.next_action` remained populated during handoff
  - `revision` increased across pause/resume/done transitions

## Troubleshooting

- If `ModuleNotFoundError: dotoday` appears:
  - run with `PYTHONPATH=src` in command line.
- If `pause/resume/done` fails on revision:
  - re-read `revision` from task file and retry with latest value.
- If no task file is found:
  - ensure capture line contains `project=...` before running `triage`.
