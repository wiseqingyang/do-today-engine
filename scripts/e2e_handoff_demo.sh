#!/usr/bin/env bash
set -euo pipefail

ROOT="${1:-$HOME/projects/DoToday/do-today-data-demo}"
DATE="${2:-2026-04-21}"

echo "[1/9] init workspace: ${ROOT}"
python3 -m dotoday.cli init --root "${ROOT}"

echo "[2/9] capture item"
python3 -m dotoday.cli capture \
  --root "${ROOT}" \
  --line "Draft pricing memo | project=work-ai-agent | deadline=2026-04-25 | priority=high | estimate=90"

echo "[3/9] triage inbox"
python3 -m dotoday.cli triage --root "${ROOT}"

echo "[4/9] ask today plan (codex perspective)"
python3 -m dotoday.cli ask --root "${ROOT}" --date "${DATE}" --query "今天做什么" --minutes 180

TASK_PATH="$(ls "${ROOT}"/projects/*/tasks/*.yaml | head -n 1)"
if [[ -z "${TASK_PATH}" ]]; then
  echo "No task file found after triage"
  exit 1
fi
echo "Task file: ${TASK_PATH}"

REVISION="$(awk '/^revision:/ {print $2}' "${TASK_PATH}")"
if [[ -z "${REVISION}" ]]; then
  echo "No revision found in task file"
  exit 1
fi

echo "[5/9] pause as codex (handoff writeback)"
python3 -m dotoday.cli pause \
  --task-path "${TASK_PATH}" \
  --revision "${REVISION}" \
  --checkpoint "已完成结构梳理，待补首版正文" \
  --next-action "补齐第一版正文并标记风险点" \
  --agent codex

REVISION="$(awk '/^revision:/ {print $2}' "${TASK_PATH}")"
echo "[6/9] resume as claude (claim ownership)"
python3 -m dotoday.cli resume \
  --task-path "${TASK_PATH}" \
  --revision "${REVISION}" \
  --agent claude \
  --lease-expires-at "2026-04-21T18:00:00+08:00"

REVISION="$(awk '/^revision:/ {print $2}' "${TASK_PATH}")"
echo "[7/9] complete as claude"
python3 -m dotoday.cli done \
  --task-path "${TASK_PATH}" \
  --revision "${REVISION}" \
  --agent claude

echo "[8/9] ask today plan after completion"
python3 -m dotoday.cli ask --root "${ROOT}" --date "${DATE}" --query "today plan" --minutes 180

echo "[9/9] verify final task status"
grep -q '^status: done$' "${TASK_PATH}"
echo "E2E handoff demo finished successfully."
