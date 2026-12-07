# ENCORE v0.4.1 架构

产品是双 Agent 研究协作 Skill；固定平台身份和人类决定构成边界。运行器只协调任务，不是第三个研究 Agent。

| 位置 | 职责 |
|---|---|
| .agents/skills/encore | Skill、工作流、证据、专业能力规则、模板、v0.3 工具 |
| src/encore/core.py | 12 个项目状态、阶段、固定身份及人类指示 |
| src/encore/orchestrator.py | 任务批次、过滤、版本、例外、汇总与人类决定 |
| src/encore/adapters.py | Antigravity / Codex 原生进程和 Mock |
| src/encore/storage.py | 唯一 project.json、原子写入、OS 锁及审计 |
| src/encore/skills.py | 直接调用现有发现、路由和记录校验 |
| encore.py / src/encore/cli.py | 本地命令入口 |

状态与数据只维护在 [架构参考](../.agents/skills/encore/references/architecture.md)，协作步骤见 [工作流](../.agents/skills/encore/references/workflow.md)。执行和恢复见 [运行器](orchestrator.md)。历史开发报告反映当时实现，不作为当前规范。
