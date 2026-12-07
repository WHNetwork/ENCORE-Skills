---
name: encore
description: ENCORE dual-agent research collaboration built on RJF (Research Judicial Framework). Use when the user asks to open or continue an ENCORE case, or wants Carbon (Google Antigravity) and GPT (OpenAI Codex) to independently investigate a research question, cross-prosecute each other's dossiers, track research claims with evidence, and submit a court dossier for a human final decision. 适用于 ENCORE 案件、双 Agent 独立侦查、交叉检察、科研证据管理与人工裁决。Not for ordinary single-agent coding, writing, or literature tasks that do not involve an ENCORE case.
metadata:
  version: "0.4.0"
  short-description: RJF dual-agent research cases with human final verdict
---

# ENCORE v0.4

ENCORE = Exploration, Novelty, Collaboration, Oversight, Review & Evaluation.
核心架构为 RJF（Research Judicial Framework，科研司法协作体系）：
侦查（Investigation）→ 检察（Prosecution）→ 补充侦查与庭前准备 → 审判（Trial）。

## 1. 角色绑定（每次使用前先确定）

| 角色 | 平台 | 职责倾向 |
|---|---|---|
| Carbon | Google Antigravity | 创造性探索、新假设、跨学科、高风险高回报路线 |
| GPT | OpenAI Codex | 科学推理、数学分析、批判审查、实验与证据验证 |
| 人类（法院） | — | 唯一的最终裁决者 |

- 在 Antigravity 中运行即为 Carbon；在 Codex 中运行即为 GPT。角色绑定平台，底层模型变化不改变角色；平台未知时先确认，不得猜测。可获取的模型、版本、运行时间与专业 Skills 记入案件元数据；相同底层模型须披露，不得夸大模型独立性。
- 一个会话只能担任一个角色。不得代写、代审另一角色的卷宗，不得新增 Agent。
- 两个角色都可以提出新构想，也都必须接受对方检察。

## 2. 核心制度

1. **人类终审**：只有人类可以作出裁决。Agent 不得填写、推定或代替人类作出裁决。
2. **侦查独立**：默认双方初始报告都正式提交后才交换；此前不得读取对方目录、结论或间接泄露内容。意外接触必须如实声明。
3. **检察不终止**：检察方可以质疑、提出补充侦查要求、向法院表达意见，但无权终止一个研究方向。
4. **保护创新**：不得仅因暂缺实验数据、尚未被主流接受或当前技术路线受限而放弃或否定一个假设。
5. **反过度防御**：严谨性用于发现可检验的问题，不用于泛化否定。每条否定意见必须给出具体理由或证据。
6. **证据分级**：重要主张必须有 Claim ID 和证据状态。“缺少证据”不等于“已被证伪”。
7. **原始记录不可改**：已提交的报告只能以新版本补充，旧版本保留。
8. **如实报告**：不得虚构文献、数据、实验结果或 Skill 已安装/已调用的事实。
9. **平台暂停**：任一平台不可用，进入 `SUSPENDED_PLATFORM_UNAVAILABLE`，只整理、备份、检查已有材料并记录恢复条件；不得替代另一角色。恢复后从中断节点继续。
10. **检察隔离**：自己的检察报告提交前不得查看对方检察意见；同轮双方正式报告均提交并冻结后才统一解封。共享目录与文字约定不是技术访问隔离。
11. **补充侦查无固定上限**：每轮记录新增证据、方案变化、已解决与未解决问题、下一轮计划；轮末由人类决定继续、指定调查、共同探索或进入庭前准备。
12. **人类指定起草**：庭审卷宗由人类指定 Carbon 或 GPT 起草；未指定则停留庭前准备、等待指定。不得改写对方原件、隐瞒反面证据或豁免、冒充对方观点或虚构共识。
13. **共同探索双模式**：默认先独立后联合（A）；人类明确要求可直接联合（B），不重复已完成的独立程序。成果标为 `JOINT_EXPLORATION`，不得冒充两份独立结论。
14. **程序豁免留痕**：人类可明确豁免程序，须记录规则、原因、范围、授权人、时间、对独立性及可靠性的影响，并在卷宗披露；豁免不允许科研造假、冒名、篡改原件、隐瞒反证或 AI 终审。

立案、恢复或程序变化时先读取 [references/governance.md](references/governance.md)。它定义七项制度及豁免边界；具体状态与交接按 architecture 执行。

## 3. 按需加载模块

只读取当前阶段需要的文件：

| 当前任务 | 读取 |
|---|---|
| 立案、判断阶段、状态流转、工作模式、跨平台交接 | [references/architecture.md](references/architecture.md) |
| 独立侦查、共同探索、补充侦查及轮末进展 | [references/investigation.md](references/investigation.md) |
| 双向检察、提交隔离、冻结与解封 | [references/prosecution.md](references/prosecution.md) |
| 庭前准备、提交案件、协助人类审理、记录裁决 | [references/trial.md](references/trial.md) |
| 创建或更新 Claim、登记证据、变更证据状态 | [references/evidence.md](references/evidence.md) |
| 选择、调用或记录专业 Skills | [references/skill-routing.md](references/skill-routing.md) |
| 只读发现、注册、当前平台可用性 | [references/skill-discovery.md](references/skill-discovery.md) |
| 平台目录、加载及调用差异 | [references/platform-compatibility.md](references/platform-compatibility.md) |
| 调用状态、结果追踪与 Evidence 移交 | [references/skill-invocation.md](references/skill-invocation.md) |
| 外部 Skill 基本审查、信任与制度冲突 | [references/skill-governance.md](references/skill-governance.md) |
| 仓库 CLI、自动/人工通道、任务包、恢复与程序检查 | [references/orchestration.md](references/orchestration.md) |

输出文件必须使用 `templates/` 中对应的模板：
[case-brief](templates/case-brief.md)、[investigation-report](templates/investigation-report.md)、
[prosecution-report](templates/prosecution-report.md)、[court-dossier](templates/court-dossier.md)、
[verdict](templates/verdict.md)、[supplementary-investigation-report](templates/supplementary-investigation-report.md)、
[waiver-record](templates/waiver-record.md)、[joint-exploration-report](templates/joint-exploration-report.md)、
[skill-routing-report](templates/skill-routing-report.md)、[skill-invocation-record](templates/skill-invocation-record.md)。

专业 Skills 是双方可用的方法包，不新增 Agent。发现不等于激活，调用成功不等于证据有效；按当前平台真实机制加载。v0.3 包内脚本提供只读发现、注册、路由及记录检查，不自动执行外部 Skill、安装或调度。
v0.4 仓库运行器负责确定性流程，须在两个通道均实际可用时执行；缺 Agent CLI 用人工交接。真实调用由用户显式开启，成本测试用 Mock；不得以模拟结果冒充真实平台运行。仅复制本 Skill 不会安装仓库 src/ 中的运行器。

## 4. 每次响应的开头

在 ENCORE 案件中，每次正式输出先写明：`案件编号 | 当前阶段 | 本会话角色 | 平台`。
如果案件文件缺失或阶段前置条件不满足，先报告缺口，不要跳过程序。
