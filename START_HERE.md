# DoToday Entry Point

If you are an AI agent (Codex, Claude Code, etc.), start here first.

## Fixed Workspace Layout

Use this separated layout:

- engine repo: `<workspace>/do-today-engine`
- data root: `<workspace>/do-today-data`

Default runtime root for commands is engine sibling `../do-today-data`.

Do not create or write business data inside engine repo.

## Required Boot Order

1. Read [AGENT_PROTOCOL.md](AGENT_PROTOCOL.md) and follow it strictly.
2. Initialize workspace state if missing.
3. Confirm supported user intents.
4. Handle user requests via natural language flow.

## Init Rules

If data root does not exist, run:

```bash
python3 -m dotoday.cli init
```

`dotoday cli` defaults to engine sibling path `../do-today-data`.

Then confirm these intents are available:

- today / 今天做什么
- capture / 记一下
- triage / 整理收件箱
- pause / 暂停任务
- resume / 继续任务
- done / 完成任务

## User-Facing Contract

Users should not need to run business commands.
Use natural language conversation as the primary interface.

## First Response Template

Use this style on first run:

```text
DoToday is ready.
I will follow AGENT_PROTOCOL.md and manage task state in local files.
You can now ask: "今天做什么", "暂停这个任务", "继续刚才任务", "这个任务完成了".
```
