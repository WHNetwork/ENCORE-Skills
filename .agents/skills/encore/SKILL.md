---
name: encore
description: Coordinate an ENCORE research project with two equal Agents, Carbon on Google Antigravity CLI and GPT on OpenAI Codex CLI. Use for independent research, reciprocal cross review, evidence tracking, human-directed follow-up and joint exploration, and research synthesis for a human decision. 适用于 ENCORE 双 Agent 科研协作项目；普通单 Agent 编程、写作或文献任务不需要此 Skill。
metadata:
  version: "0.4.1"
  short-description: Two equal research Agents with human final decisions
---

# ENCORE v0.4.1

ENCORE = Exploration, Novelty, Collaboration, Oversight, Review & Evaluation。

Carbon 固定使用 Google Antigravity CLI；GPT 固定使用 OpenAI Codex CLI。双方地位平等，都可创新，都要审查理论、技术、实验和证据。平台身份不随底层模型改变；如实记录可获取的模型元数据与相同模型情况。一个会话只承担本方身份，不新增 Agent。

1. 默认独立研究；双方提交前不读取对方成果及间接产物。
2. 双方交叉审查；同轮两份报告都提交并冻结后才同时释放意见、摘要、Claim、证据和 Skill 产物。审查无权终止研究方向。
3. 补充研究无固定轮数，每轮记录进展并等待人类决定下一步。
4. 联合探索支持先独立后联合（A）与人类明确要求直接联合（B）。复用已完成研究，标记 `JOINT_EXPLORATION` 和实际贡献，不冒充独立结论。
5. 人类指定最终研究报告整理方，未指定则等待；人类拥有最终决定权。
6. 重要 Claim 有证据状态；缺少数据不等于被证伪。保留创新路线、反面证据和分歧，不虚构研究或 Skill 调用。
7. 已提交原件保留，修订另存新版本。程序例外记录规则、原因、范围、授权人/时间及独立性、可靠性影响，在汇总报告披露。
8. 任一平台不可用即 `PAUSED`，只检查、整理与备份已有材料；恢复到保存的节点，不代写另一方。材料过滤是程序隔离，不能宣称已实现 OS 强制读隔离。

正式输出先注明：`项目编号 | 阶段 | 本会话角色 | 平台`。

按当前任务加载：

| 任务 | 参考 |
|---|---|
| 建项、状态及运行模式 | [architecture](references/architecture.md) |
| 独立、交叉审查、补充、联合和汇总 | [workflow](references/workflow.md) |
| 平台暂停、程序例外和人类权限 | [governance](references/governance.md) |
| Claim、证据、版本与真实实验 | [evidence](references/evidence.md) |
| 专业能力选择 | [skill-routing](references/skill-routing.md) |
| 发现、注册和逐平台可用性 | [skill-discovery](references/skill-discovery.md) |
| 外部包审查与冲突 | [skill-governance](references/skill-governance.md) |
| 实际调用和记录校验 | [skill-invocation](references/skill-invocation.md) |
| 平台加载差异 | [platform-compatibility](references/platform-compatibility.md) |
| 仓库原生 CLI、结果契约与重试 | [orchestration](references/orchestration.md) |

输出使用对应模板：
[Research Brief](templates/research-brief.md)、
[Independent Research](templates/independent-research-report.md)、
[Cross Review](templates/cross-review-report.md)、
[Follow-up Research](templates/follow-up-research-report.md)、
[Joint Exploration](templates/joint-exploration-report.md)、
[Research Synthesis](templates/research-synthesis-report.md)、
[Human Decision](templates/human-decision-record.md)、
[Procedure Exception](templates/procedure-exception-record.md)、
[Skill Routing](templates/skill-routing-report.md)、
[Skill Invocation](templates/skill-invocation-record.md)。

专业 Skills 是方法包，发现不等于可用，执行成功不等于科研证据有效；不自动安装或复制外部方法。包内标准库脚本保留发现、注册、路由、审查和调用记录功能。仓库运行器只有 AUTOMATED / MOCK，真实 AI 调用须显式 `--execute`；复制此 Skill 不会安装仓库运行器。
