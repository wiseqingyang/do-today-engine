import os
import subprocess
import tempfile
import unittest
from pathlib import Path


class CliEndToEndTests(unittest.TestCase):
    def test_init_capture_triage_today_flow(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "workspace"
            env = dict(os.environ)
            env["PYTHONPATH"] = "src"

            init = subprocess.run(
                ["python3", "-m", "dotoday.cli", "init", "--root", str(root)],
                cwd=Path(__file__).resolve().parents[1],
                capture_output=True,
                text=True,
                env=env,
                check=True,
            )
            self.assertIn("Initialized workspace", init.stdout)

            subprocess.run(
                [
                    "python3",
                    "-m",
                    "dotoday.cli",
                    "capture",
                    "--root",
                    str(root),
                    "--line",
                    "Draft pricing memo | project=work-ai-agent | deadline=2026-04-25 | priority=high | estimate=90",
                ],
                cwd=Path(__file__).resolve().parents[1],
                capture_output=True,
                text=True,
                env=env,
                check=True,
            )

            triage = subprocess.run(
                ["python3", "-m", "dotoday.cli", "triage", "--root", str(root)],
                cwd=Path(__file__).resolve().parents[1],
                capture_output=True,
                text=True,
                env=env,
                check=True,
            )
            self.assertIn("Created 1 task(s)", triage.stdout)

            today = subprocess.run(
                ["python3", "-m", "dotoday.cli", "today", "--root", str(root), "--date", "2026-04-20", "--minutes", "180"],
                cwd=Path(__file__).resolve().parents[1],
                capture_output=True,
                text=True,
                env=env,
                check=True,
            )
            self.assertIn("task-draft-pricing-memo", today.stdout)

    def test_ask_today_natural_language_flow(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "workspace"
            env = dict(os.environ)
            env["PYTHONPATH"] = "src"

            subprocess.run(
                ["python3", "-m", "dotoday.cli", "init", "--root", str(root)],
                cwd=Path(__file__).resolve().parents[1],
                capture_output=True,
                text=True,
                env=env,
                check=True,
            )
            subprocess.run(
                [
                    "python3",
                    "-m",
                    "dotoday.cli",
                    "capture",
                    "--root",
                    str(root),
                    "--line",
                    "Draft pricing memo | project=work-ai-agent | deadline=2026-04-25 | priority=high | estimate=90",
                ],
                cwd=Path(__file__).resolve().parents[1],
                capture_output=True,
                text=True,
                env=env,
                check=True,
            )
            subprocess.run(
                ["python3", "-m", "dotoday.cli", "triage", "--root", str(root)],
                cwd=Path(__file__).resolve().parents[1],
                capture_output=True,
                text=True,
                env=env,
                check=True,
            )

            ask = subprocess.run(
                [
                    "python3",
                    "-m",
                    "dotoday.cli",
                    "ask",
                    "--root",
                    str(root),
                    "--date",
                    "2026-04-21",
                    "--minutes",
                    "180",
                    "--query",
                    "今天做什么",
                ],
                cwd=Path(__file__).resolve().parents[1],
                capture_output=True,
                text=True,
                env=env,
                check=True,
            )
            self.assertIn("intent: today_plan", ask.stdout)
            self.assertIn("task-draft-pricing-memo", ask.stdout)


if __name__ == "__main__":
    unittest.main()
