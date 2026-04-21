from pathlib import Path


PROJECT_TEMPLATE = """slug: sample-project
title: Sample Project
status: active
priority: medium
deadline: null
active_tasks: []
"""

TASK_TEMPLATE = """id: sample-task
title: Sample Task
project: sample-project
status: queued
priority: medium
deadline: null
energy: medium
estimate_minutes: 30
blocked_by: []
depends_on: []
context:
  files: []
  links: []
  notes: []
recovery:
  last_checkpoint: ""
  next_action: ""
  ready_to_resume: false
  handoff_note: ""
scheduling:
  today_candidate: false
  urgency_score: 0
  importance_score: 0
owner:
  agent: null
  lease_expires_at: null
revision: 0
meta:
  created_at: ""
  updated_at: ""
"""


def bootstrap_workspace(root: Path) -> None:
    (root / "inbox").mkdir(parents=True, exist_ok=True)
    (root / "projects").mkdir(parents=True, exist_ok=True)
    (root / "today").mkdir(parents=True, exist_ok=True)
    (root / "templates").mkdir(parents=True, exist_ok=True)

    (root / "inbox" / "capture.md").write_text("", encoding="utf-8")
    (root / "templates" / "project.template.yaml").write_text(PROJECT_TEMPLATE, encoding="utf-8")
    (root / "templates" / "task.template.yaml").write_text(TASK_TEMPLATE, encoding="utf-8")
