# DoToday Agent Protocol (V1)

This protocol defines how AI agents (for example Codex and Claude Code) must read, write, and hand off work in DoToday.

## 0. Deployment Layout (Mandatory)

Use separated paths in the same parent workspace:

- engine: `<workspace>/do-today-engine`
- data root: `<workspace>/do-today-data`

Default behavior:

- root-based CLI commands default to engine sibling path `../do-today-data`
- this is resolved from current engine repository location

Rules:

- Agents must execute from engine repo context.
- Agents must write business state only under data root.
- Agents must not create data directories inside engine repository.

## 1. Scope

V1 protocol applies to:

- task state files: `projects/<project>/tasks/*.yaml`
- project index files: `projects/<project>/project.yaml`
- inbox capture file: `inbox/capture.md`
- derived daily plan files: `today/YYYY-MM-DD.yaml`

All paths above are relative to data root (`<workspace>/do-today-data` by default).

## 2. Source Of Truth

Agents must treat local files as the only source of truth.

- Never rely on model memory for task state.
- Always re-read file state before writing.
- Do not infer hidden state not present in files.

## 3. Required Task Fields

For started tasks (`status` not `queued`), these fields must be kept valid:

- `recovery.last_checkpoint`
- `recovery.next_action`
- `recovery.ready_to_resume`
- `owner.agent`
- `owner.lease_expires_at`
- `revision`

## 4. Revision And Conflict Rule

Every write to `task.yaml` must use optimistic concurrency:

1. Read current file and get `revision`.
2. Prepare update against that revision.
3. Write with expected revision.
4. If revision conflict occurs, re-read and retry with merge intent.

Conflict handling:

- Keep latest valid `recovery.next_action`.
- Do not silently overwrite another agent's newer update.

## 5. Lease Rule

`owner.lease_expires_at` is a soft ownership lease.

- If lease is still valid and owned by another agent, avoid state overwrite.
- If lease is expired, another agent may claim ownership.
- Claiming ownership must update:
  - `owner.agent`
  - `owner.lease_expires_at`
  - `revision`

## 6. Handoff Contract

When stopping or handing off, agent must write:

- `status` (`paused` or `active`)
- `recovery.last_checkpoint`
- `recovery.next_action`
- `recovery.handoff_note`
- `owner.agent` (next owner or `null`)
- `revision`

Hard requirement:

- Agent must not exit task context without writing `recovery.next_action`.

## 7. Standard Intents (V1)

Natural language intents should map to existing CLI behaviors:

- `today` / `今天做什么` -> `ask` or `today`
- `capture` / `记一下` -> `capture`
- `triage` / `整理收件箱` -> `triage`
- `pause` / `先暂停` -> `pause`
- `resume` / `继续这个任务` -> `resume`
- `done` / `完成了` -> `done`

If intent is unsupported:

- Return explicit `intent: unknown`
- Ask user to rephrase with supported V1 intent

## 8. Read Sequence For Resume

Before resuming a task, agent should read in this order:

1. `projects/<project>/project.yaml`
2. target `projects/<project>/tasks/<task>.yaml`
3. latest relevant `projects/<project>/logs/*.md` (if exists)
4. latest `today/YYYY-MM-DD.yaml` (optional context)

## 9. Write Sequence For Resume

On successful resume:

1. set `status: active`
2. set `owner.agent` to current agent id
3. set `owner.lease_expires_at` to a future timestamp
4. increment `revision` through normal save path

## 10. Daily Plan Rule

`today/YYYY-MM-DD.yaml` is derived output, not canonical state.

- Agents may regenerate it at any time.
- If task revisions changed, consider plan stale and rebuild.
- Never treat today plan as replacement for task state.

## 11. File Safety Rules

- Do not delete task files automatically in V1.
- Do not mass-edit unrelated projects while handling one task.
- Keep YAML valid and minimally modified.
- Prefer append-only for human logs.

## 12. Agent Identity

Use stable, short ids in `owner.agent`, for example:

- `codex`
- `claude`
- `claude-code`

Avoid ephemeral ids unless required by runtime.

## 13. Minimal Checklist For Any Agent Action

Before action:

- Read latest files.
- Confirm target task and revision.

After action:

- Persist updated task state.
- Confirm write success.
- Return what changed and next action.

## 14. V1 Limits

This protocol does not define:

- multi-user ACL
- remote sync conflict resolution
- automatic scheduling from external calendars
- autonomous execution permissions

Those belong to V2+.
