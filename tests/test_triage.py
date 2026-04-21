import tempfile
import unittest
from pathlib import Path

from dotoday.bootstrap import bootstrap_workspace
from dotoday.inbox import triage_inbox


class InboxTriageTests(unittest.TestCase):
    def test_triage_creates_project_and_task_files_from_structured_capture(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "dotoday"
            bootstrap_workspace(root)
            capture_path = root / "inbox" / "capture.md"
            capture_path.write_text(
                "- [ ] Draft pricing memo | project=work-ai-agent | deadline=2026-04-25 | priority=high | estimate=90\n",
                encoding="utf-8",
            )

            result = triage_inbox(root)

            self.assertEqual(result.created_tasks, ["task-draft-pricing-memo"])
            self.assertTrue((root / "projects" / "work-ai-agent" / "project.yaml").exists())
            self.assertTrue((root / "projects" / "work-ai-agent" / "tasks" / "task-draft-pricing-memo.yaml").exists())


if __name__ == "__main__":
    unittest.main()
