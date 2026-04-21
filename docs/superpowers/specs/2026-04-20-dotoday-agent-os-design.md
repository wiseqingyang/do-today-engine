# DoToday Agent OS Design

Date: 2026-04-20
Topic: AI-native TODO system for agent handoff and daily orchestration
Status: Draft approved in conversation, written for review

## 1. Summary

DoToday is not a conventional TODO app. It is a file-backed task operating layer for AI agents such as Codex and Claude Code. The system's job is to preserve work state in local files so any compatible agent can answer "what should I do today?" and continue interrupted work without depending on model memory.

The core design principle is:

- files are the source of truth
- recovery state is the most important object
- today's plan is a derived execution view, not the canonical state

## 2. Product Role

V1 is positioned as an `Agent collaboration layer`.

It is not primarily:

- a reminder app
- a calendar replacement
- a generic workflow engine

It is primarily:

- a local task system that stores project and task state in files
- a handoff layer that lets one agent stop and another resume
- a planning layer that produces a daily action orchestration from file state

## 3. Goals

V1 must solve these problems:

1. Persist projects, tasks, deadlines, and recovery points in local files.
2. Allow both humans and agents to update those files.
3. Generate a usable "today plan" when the user asks what to do today.
4. Let another agent resume interrupted work with minimal re-reading.

## 4. Non-Goals

V1 does not need to solve these problems:

- deep sync with external systems such as calendars, GitHub, Feishu, or Notion
- multi-user collaboration
- automatic execution of tasks
- replacing a full calendar or project management suite
- a full workflow engine with complex state machines

## 5. Core Concepts

### 5.1 Project

A `Project` is the container for a longer-running goal. It defines the goal, constraints, phase, project-level priority, and task membership.

### 5.2 Task

A `Task` is the smallest meaningful work unit that can be scheduled, resumed, paused, blocked, or completed.

### 5.3 Recovery Point

A `Recovery Point` is the critical handoff object. It records:

- what was completed
- what the next action is
- what a new agent needs to read or know before continuing

This is the main product differentiator. The system is valuable not because a task exists, but because the task can be resumed reliably.

### 5.4 Today Plan

A `Today Plan` is a derived daily execution plan made from project and task files. It is not the source of truth. It can be rebuilt whenever task state changes.

## 6. Storage Model

V1 uses a mixed storage model:

- project-level index files
- task-level state files
- derived daily plan files
- append-only logs

Recommended layout:

```text
dotoday/
  inbox/
    capture.md
  projects/
    work-ai-agent/
      project.yaml
      tasks/
        task-ship-v1.yaml
        task-user-research.yaml
      logs/
        2026-04-20.md
    life-health/
      project.yaml
      tasks/
        task-dental-checkup.yaml
  today/
    2026-04-20.yaml
  templates/
    project.template.yaml
    task.template.yaml
```

## 7. File Responsibilities

### 7.1 `project.yaml`

Stores project-level metadata and coordination state:

- project goal
- current phase
- deadlines
- priority rules
- active tasks
- dependencies across tasks

### 7.2 `tasks/*.yaml`

Stores the main task state and recovery data. This is the most important file type for handoff.

### 7.3 `logs/YYYY-MM-DD.md`

Stores append-only daily activity notes for audit and review. Logs help explain what happened but are not the primary state.

### 7.4 `today/YYYY-MM-DD.yaml`

Stores the generated plan for the day. This file exists to make interruption and same-day continuation easier. It can be marked stale and regenerated.

### 7.5 `inbox/capture.md`

Stores quick captures from either the user or an agent before they are triaged into structured project/task files.

## 8. Task File Schema

Each task file should contain at least the following fields:

```yaml
id: task-ship-v1
title: 发布 V1 方案
project: work-ai-agent
status: active
priority: high
deadline: 2026-04-25
energy: deep
estimate_minutes: 90
blocked_by: []
depends_on: []
context:
  files: []
  links: []
  notes: []
recovery:
  last_checkpoint: 已完成需求梳理，待输出定价方案
  next_action: 起草定价方案初稿，控制在一页内
  ready_to_resume: true
  handoff_note: 下一个 Agent 不需要重读全部文档，只看 pricing.md 和 notes/market.md
scheduling:
  today_candidate: true
  urgency_score: 8
  importance_score: 9
owner:
  agent: codex
  lease_expires_at: 2026-04-20T15:00:00+08:00
revision: 12
meta:
  created_at: 2026-04-20T09:00:00+08:00
  updated_at: 2026-04-20T14:00:00+08:00
```

Schema requirements:

- `recovery` must always exist for any task that has started
- `revision` increments on every successful write
- `owner` is advisory for lightweight coordination, not a hard distributed lock

## 9. Daily Planning Logic

When the user asks "what should I do today?", the system should generate a `Today Plan` rather than a flat list.

### 9.1 Candidate Selection

Start with tasks that are:

- `active`
- near a deadline
- explicitly marked `today_candidate: true`

Exclude tasks that are:

- `blocked`
- `waiting`
- `done`
- `cancelled`

### 9.2 Ranking Factors

Rank candidates with these factors:

1. deadline urgency
2. project priority
3. task importance and value
4. existence of a clear recovery point
5. duration suitability for today's available execution windows

The objective is not theoretical optimality. The objective is to select tasks that are both important and resumable.

### 9.3 Output Format

The plan should be organized into execution blocks rather than a plain checklist:

```yaml
date: 2026-04-20
plan_status: draft
blocks:
  - order: 1
    task_id: task-ship-v1
    objective: 完成定价方案初稿
    planned_minutes: 90
    start_hint: morning
    success_checkpoint: 产出一页定价草稿
    interruption_policy: 若被打断，至少补写 next_action
  - order: 2
    task_id: task-dental-checkup
    objective: 完成预约
    planned_minutes: 15
    start_hint: afternoon
    success_checkpoint: 预约完成或记录失败原因
buffer:
  planned_minutes: 45
```

### 9.4 Required Properties of Each Block

Each block must answer:

- what the single goal is
- what counts as done
- what must be written back if the block is interrupted

### 9.5 Decision Mode

The system uses a mixed decision mode:

- generate a first-pass plan from file state without forcing the user through a questionnaire
- ask follow-up questions only if critical variables are missing, such as total available time, energy level, or unexpected interruptions

## 10. Task Lifecycle and Agent Handoff

V1 uses a simple task status model:

- `queued`
- `active`
- `paused`
- `blocked`
- `waiting`
- `done`
- `cancelled`

The most important part is not the labels, but the transitions and required writes.

### 10.1 Start

When an agent starts work on a task, it writes:

- `status: active`
- `owner.agent`
- `owner.started_at` if tracked
- any change to whether the previous `recovery.next_action` has been consumed

### 10.2 Interrupt or Handoff

When an agent is interrupted or intentionally hands off, it must update:

- `status` to either `paused` or remain `active`, depending on intent
- `recovery.last_checkpoint`
- `recovery.next_action`
- `recovery.handoff_note`
- `owner.agent` to either `null` or the next agent identifier

Hard rule:

- before leaving a task, an agent must write at least `recovery.next_action`

### 10.3 Resume

When a new agent resumes a task, it should not re-read the entire world. It should read:

1. project goal and constraints from `project.yaml`
2. current `recovery` in the task file
3. the most recent relevant log entry if needed

## 11. Conflict Prevention and Coordination

V1 uses a lightweight coordination mechanism based on `lease` and `revision`.

### 11.1 Lease

`owner.lease_expires_at` indicates soft ownership. Other agents should avoid writing main state while the lease is valid.

If the lease expires, another agent may take over.

### 11.2 Revision

`revision` increments on each write. If an agent sees that the revision changed before writing, it must re-read before deciding whether to merge or overwrite.

This is intentionally not a strong consistency system. The design goal is to make conflicts detectable and recoverable.

## 12. Input Model

V1 should use a dual-channel input model: file-first, agent-assisted.

### 12.1 Direct File Editing

The user can directly edit:

- `project.yaml`
- `task.yaml`
- `inbox/capture.md`

This keeps the system independent of any single agent or interface.

### 12.2 Natural Language via Agent

The user can instruct an agent in natural language, for example:

- add a new task
- move a task to a later date
- lower priority
- pause work and record the current checkpoint

The agent's job is to translate those requests into file updates.

### 12.3 Quick Capture

Any unstructured thought goes into `inbox/capture.md`. Later, the agent performs triage:

- assign project
- decide whether a new task file is needed
- infer or request deadline and next action if missing

## 13. Minimal Interaction Surface

V1 only needs a small command or intent set:

- `capture`
- `triage`
- `today`
- `pause`
- `resume`
- `done`

These do not need to be implemented as literal CLI commands in V1. They may first exist as agent-understood intents, as long as the resulting file semantics are consistent.

## 14. Error Handling

V1 should prioritize recoverability over intelligence.

### 14.1 Incomplete Information

If a task is missing deadline, project, or next action, the agent may still parse the task but should mark derived outputs with `needs_clarification` instead of silently inventing facts.

### 14.2 File Conflict

If `revision` changed before write, the agent must stop, re-read, and either merge or surface a conflict.

### 14.3 Lease Expiration

If an agent disappears and leaves a task in `active`, another agent may recover the task after lease expiry.

### 14.4 Stale Today Plan

If task state changes after `today/YYYY-MM-DD.yaml` is generated, that plan should be marked `stale` and regenerated on the next `today` request.

### 14.5 Structural Damage

If a YAML or Markdown file is malformed due to manual editing, the agent should identify the structural problem and propose the smallest valid repair instead of guessing at business intent.

## 15. Conflict Policy by File Type

Different file types should be handled differently:

- `project.yaml`: index-like and relatively sensitive; prefer explicit user confirmation on conflicting edits
- `task.yaml`: primary state; prefer preserving the latest valid recovery information
- `today/*.yaml`: derived and disposable; can be rebuilt freely
- `logs/*.md`: append-only; should not be rewritten

## 16. End-to-End Validation Scenarios

V1 should be validated against these scenarios:

1. a new item enters `inbox` and is triaged into project and task files
2. multiple active tasks produce a valid daily plan
3. an in-progress task is paused and writes back a usable recovery point
4. Agent A stops and Agent B resumes using only the files
5. the user edits a task file manually and the system still works
6. two agents try to update the same task and a revision conflict is detected instead of silently overwriting

## 17. Success Criteria

V1 is successful if:

1. asking "what should I do today?" reliably produces an actionable today plan
2. interrupted work can be resumed by another agent with minimal re-reading
3. local files remain the source of truth even when edited by hand
4. interruptions and conflicts do not erase the ability to continue the task

## 18. Recommended Implementation Direction

The recommended implementation strategy is:

- build a file-backed task operating system
- borrow only lightweight state semantics from workflow engines
- keep V1 simple, local-first, and resilient

The design intentionally favors:

- durability over polish
- recoverability over scheduling sophistication
- transparent file state over hidden agent memory

## 19. Immediate Next Step

After spec review, the next step should be a concrete implementation plan covering:

- filesystem schema creation
- task and project parsing
- today-plan generation
- pause and resume flows
- conflict detection
- initial CLI or agent intent surface
