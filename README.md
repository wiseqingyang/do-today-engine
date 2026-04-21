# DoToday

Local-first task orchestration for AI agents.

Entry point for agents: [START_HERE.md](START_HERE.md)
中文说明见: [README.zh-CN.md](README.zh-CN.md)
Agent handoff protocol: [AGENT_PROTOCOL.md](AGENT_PROTOCOL.md)

## Final User Experience (Agent-First)

After cloning this repo, end users should interact with DoToday through an AI agent only.
Users do not need to run business commands manually.

User-facing flow:

1. Clone the repo and open the project in an agent environment (Codex, Claude Code, etc.).
2. Send the DoToday protocol prompt to the agent one time.
3. Use natural language only:
   - "what should I do today?"
   - "pause this task"
   - "resume the previous task"
   - "this task is done"

The agent handles state reads/writes in local files and keeps work resumable across agent switches.

## Fixed Directory Mode

Use this deployment layout:

- engine repo: `<workspace>/do-today-engine`
- data root: `<workspace>/do-today-data`

Data and engine must stay isolated:

- keep all business data under `do-today-data`
- keep code/docs under `do-today-engine`
- do not write `do-today-data` inside engine repo

## First-Time Onboarding (One-Time)

1. User opens the project directory in an agent environment.
2. User asks agent: "Initialize DoToday workspace and confirm readiness."
3. Agent prepares workspace/state files and returns available intents.

## Daily Usage Flow (Chat Only)

1. User asks: "what should I do today?"
2. Agent returns an action plan for today (ordered blocks + time budget).
3. During execution, user can interrupt with:
   - "pause this task"
   - "add a new task"
   - "resume the previous task"
4. Agent writes state updates and returns next actions.
5. User says: "this task is done"
6. Agent marks completion and refreshes remaining plan.

## Multi-Agent Handoff Flow

1. Agent A writes checkpoint + next action before handoff.
2. User switches to Agent B and says: "resume previous task".
3. Agent B reads the same local state and continues.
4. Progress remains in files as the source of truth.

## Acceptance Criteria (User-Level)

1. No command knowledge required for end users.
2. Natural language covers plan -> pause -> resume -> done loop.
3. Different agents can continue the same task context.
4. Task state remains traceable in local files.

## Maintainer Quickstart (Implementation Detail)

```bash
cd <workspace>/do-today-engine
python3 -m dotoday.cli init
python3 -m dotoday.cli capture --line "Draft pricing memo | project=work-ai-agent | deadline=2026-04-25 | priority=high | estimate=90"
python3 -m dotoday.cli triage
python3 -m dotoday.cli today --date 2026-04-20 --minutes 180
python3 -m dotoday.cli ask --date 2026-04-21 --query "what should I do today?" --minutes 180
```

By default, all root-based commands use engine sibling path `../do-today-data`.
You can still override via `--root <external-path>` if needed.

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
- `ask` (natural language entry for v1)

## E2E Handoff Demo

Run a complete Codex -> Claude handoff rehearsal:

```bash
PYTHONPATH=src bash scripts/e2e_handoff_demo.sh <workspace>/do-today-data-demo 2026-04-21
```

Checklist: [docs/agent-handoff-e2e-checklist.md](docs/agent-handoff-e2e-checklist.md)
