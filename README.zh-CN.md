# DoToday（中文说明）

一个面向 AI Agent 的本地优先任务编排工具。  
核心目标是把任务状态落到文件中，让不同 Agent 可以中断后继续接力。

Agent 协作协议见: [AGENT_PROTOCOL.md](AGENT_PROTOCOL.md)

## 固定目录模式（推荐）

请使用这套固定结构：

- 代码仓库：`<workspace>/do-today-engine`
- 数据目录：`<workspace>/do-today-data`

隔离原则：

- 业务数据只写入 `do-today-data`
- 代码和文档只放在 `do-today-engine`
- 不要在代码仓库内创建任务数据目录

## 快速开始

```bash
cd <workspace>/do-today-engine

# 1) 初始化数据目录
python3 -m dotoday.cli init

# 2) 记录事项到 inbox
python3 -m dotoday.cli capture --line "Draft pricing memo | project=work-ai-agent | deadline=2026-04-25 | priority=high | estimate=90"

# 3) 把 inbox 归档成结构化任务
python3 -m dotoday.cli triage

# 4) 生成今日计划
python3 -m dotoday.cli today --date 2026-04-21 --minutes 180

# 5) 自然语言问 Agent（V1 入口）
python3 -m dotoday.cli ask --date 2026-04-21 --query "今天做什么" --minutes 180
```

默认数据目录是代码仓同级的 `../do-today-data`，也可通过 `--root` 覆盖为外部目录。

## 目录结构

初始化后，`--root` 指向的数据目录会包含：

- `inbox/capture.md`: 临时记录入口
- `projects/<project>/project.yaml`: 项目索引
- `projects/<project>/tasks/*.yaml`: 任务状态文件（含 recovery、revision）
- `today/YYYY-MM-DD.yaml`: 今日计划（派生结果，可重建）
- `templates/*.yaml`: 模板文件

## 命令说明

- `init`: 初始化数据目录结构
- `capture`: 追加一条记录到 `inbox/capture.md`
- `triage`: 将带 `project=` 的记录转成任务文件
- `today`: 基于任务状态生成当天行动编排
- `pause`: 中断任务并写入恢复点
- `resume`: 重新接手任务并更新 owner/lease
- `done`: 标记任务完成
- `ask`: 自然语言入口（V1 当前支持“今天做什么 / today plan”类意图）

## Capture 行格式

推荐格式：

```text
- [ ] 任务标题 | project=项目slug | deadline=YYYY-MM-DD | priority=high | estimate=90
```

说明：

- `project` 为必填（用于 triage 归档）
- `deadline`、`priority`、`estimate` 可选
- 未带 `project=` 的行会保留在 inbox，不会转为任务

## 中断与恢复（关键用法）

使用 `pause` 时必须写清：

- `checkpoint`: 当前做到哪里
- `next-action`: 下一步做什么

示例：

```bash
python3 -m dotoday.cli pause \
  --task-path /abs/path/to/task.yaml \
  --revision 1 \
  --checkpoint "已完成需求梳理" \
  --next-action "起草定价方案第一版" \
  --agent codex
```

恢复示例：

```bash
python3 -m dotoday.cli resume \
  --task-path /abs/path/to/task.yaml \
  --revision 2 \
  --agent claude \
  --lease-expires-at "2026-04-21T18:00:00+08:00"
```

完成示例：

```bash
python3 -m dotoday.cli done \
  --task-path /abs/path/to/task.yaml \
  --revision 3 \
  --agent codex
```

## 重要规则

- 已开始任务必须保持 `recovery.next_action` 可用
- 写回任务状态时必须使用当前 `revision`
- `today` 结果是派生视图，不是事实源；状态变化后可重新生成

## 当前版本边界（V1）

已支持：

- 文件落地的任务状态管理
- 基础 today 编排
- 中断/恢复/完成流转
- 基于 `revision` 的冲突防护

未支持：

- 外部平台同步（如日历、Notion、GitHub）
- Web/桌面图形界面
- 多人协作权限体系

## 端到端交接演练

可直接执行一套 Codex -> Claude 的交接演练：

```bash
PYTHONPATH=src bash scripts/e2e_handoff_demo.sh <workspace>/do-today-data-demo 2026-04-21
```

验收清单见：[docs/agent-handoff-e2e-checklist.md](docs/agent-handoff-e2e-checklist.md)
