import tempfile
import unittest
from pathlib import Path

from dotoday.bootstrap import bootstrap_workspace


class BootstrapWorkspaceTests(unittest.TestCase):
    def test_bootstrap_workspace_creates_required_tree(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "dotoday"
            bootstrap_workspace(root)

            self.assertTrue((root / "inbox" / "capture.md").exists())
            self.assertTrue((root / "today").exists())
            self.assertTrue((root / "projects").exists())
            self.assertTrue((root / "templates" / "project.template.yaml").exists())
            self.assertTrue((root / "templates" / "task.template.yaml").exists())


if __name__ == "__main__":
    unittest.main()
