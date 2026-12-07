# ENCORE v0.4 架构说明

本文件为人类概览。执行规则以 [SKILL.md](../.agents/skills/encore/SKILL.md)、[治理制度](../.agents/skills/encore/references/governance.md) 与模块规范为准。

## 1. 设计与身份

Carbon / Google Antigravity 侧重创新、跨领域探索；GPT / OpenAI Codex 侧重理论、数学、科学审查。双方独立调查、对等审查，均能提出创新方案。
角色由平台固定，不随模型变更；运行信息可获取时记录模型/版本/时间/实际专业 Skills，同模型如实披露。只有两个 Agent，人类是唯一最终裁决者。

## 2. 四阶段与主要状态

```mermaid
flowchart TD
    C[CREATED 人类确认立案] --> I[INVESTIGATION_IN_PROGRESS]
    I --> IC[INVESTIGATION_COMPLETED]
    IC --> P[PROSECUTION_IN_PROGRESS]
    P --> PP[PROSECUTION_PARTIALLY_SUBMITTED 一方已交]
    PP -->|同轮双方正式提交并冻结| PS[PROSECUTION_SUBMITTED 双方齐备]
    PS -->|统一释放事件| PU[PROSECUTION_UNSEALED]
    PU --> S[SUPPLEMENTARY_INVESTIGATION]
    S -->|人类继续/指定/联合| S
    S -->|人类要求新轮复检| P
    S -->|人类结束补充| PT[PRE_TRIAL]
    PU --> PT
    IC -->|检察整体获明确豁免并披露| PT
    PT -->|无指定| W[WAITING_FOR_DRAFTER]
    W -->|人类指定 Carbon/GPT| PT
    PT -->|指定者卷宗齐备| R[READY_FOR_TRIAL]
    R -->|人类开始审理| T[TRIAL_IN_PROGRESS]
    T --> H[WAITING_FOR_HUMAN_VERDICT]
    H -->|继续质证| T
    T -->|人类发回| S
    H -->|人类发回| S
    H -->|人类裁决| A[ADOPTED / REJECTED / DEFERRED]
    T -->|人类裁决| A
    A -->|人类指示归档| AR[ARCHIVED]
    X[SUSPENDED_PLATFORM_UNAVAILABLE 保存原状态/节点]
    I -.任一活动状态平台故障.-> X
    X -.平台恢复回原节点；人类暂缓条件保留.-> I
```

图中暂停箭头代表全局规则，非只适用于侦查；实际恢复到保存的状态与具体节点。
完整 21 状态的进入/退出条件、允许/禁止操作和下一状态见 [Core 状态表](../.agents/skills/encore/references/architecture.md#22-案件状态)。
人类暂缓是 DEFERRED，与平台故障暂停分开；采纳/否决均需人类有效裁决。

## 3. 七模块

| 模块 | v0.4 职责与规范 |
|---|---|
| Core | [生命周期、模式、授权、豁免、暂停恢复与状态](../.agents/skills/encore/references/architecture.md) |
| Investigation | [独立报告、A/B 联合、补充与每轮进展](../.agents/skills/encore/references/investigation.md) |
| Prosecution | [双向审查、隔离、提交冻结、统一解封](../.agents/skills/encore/references/prosecution.md) |
| Trial | [人类指定起草、完整卷宗、质证、技术调查与裁决](../.agents/skills/encore/references/trial.md) |
| Evidence | [Claim、目录、原件、版本、实验与引用](../.agents/skills/encore/references/evidence.md) |
| Skill Router | [可执行发现、注册、任务匹配、基本审查、真实平台交接与调用追踪](../.agents/skills/encore/references/skill-routing.md) |
| Orchestrator & Platform Adapter | [平台映射、独立会话、双 CLI/IDE 交接接口](../.agents/skills/encore/references/architecture.md#4-orchestrator--platform-adapter) |

## 4. 证据状态与决定分离

| 状态 | 含义 |
|---|---|
| Hypothesis | 待检验假设 |
| Plausible | 有理论/可核查文献支持 |
| Implemented | 已实现，尚未实验验证 |
| Tested | 有实际实验/测试支持 |
| Reproduced | 写明独立条件的重复验证 |
| Contradicted | 有反驳证据，限定成立范围 |
| Unresolved | 证据冲突或解读分歧 |

不是线性评分；任何状态可依新证据变更。缺少实验不否定已有理论/实现，也不能被当成反证。
人类采纳不自动升级证据，否决不自动证伪。原始报告、失败实验、反面证据与版本都保留。

## 5. 程序隔离与实现边界

默认 relay：两个平台独立会话与目录，人类按准许清单交换，未释放的 Claim/证据/Skill 输出同样隔离。
共享目录只能约定禁读，不能提供权限强制。检察首份提交为 PROSECUTION_PARTIALLY_SUBMITTED，第二份同轮正式提交冻结后为 PROSECUTION_SUBMITTED，之后统一解封。登记中不放结论，解封不改原件。

v0.4 已将这些程序实现为确定性状态检查和任务/提交/解封接口，手工 relay 仍可使用。尚无 OS 读访问强隔离或自动科学裁决；真实平台范围见 [平台能力报告](platform-capability-report.md)。

## 6. v0.3 专业能力数据流

配置根 → 只读发现元数据 → 本机逐平台注册表 → 任务/阶段/授权匹配 → 基本审查与主机确认 → 各平台真实加载执行 → 独立调用记录 → Evidence 审查。外部候选库单独保留来源元数据，不能越过安装与激活确认。

新增两份统一模板使当前模板总数为十。包内 config/scripts 随 Skill 复制，脚本使用 Python 标准库；没有新增顶层模块或 RJF 状态。六类能力按当前问题动态选，同一能力双方可重复使用，各自留记录。Pre-Trial、Post-Verdict 是工作节点，不把四阶段变为六阶段。

匹配器检查显式交接元数据并提供本机候选建议，不调用语义模型或启动 CLI。任务分析、实际平台调用、信任决定与 Evidence 实质审查仍由当前角色执行，人类保留最终裁决。v0.3 验证边界见 [开发报告](../ENCORE_v0.3_Development_Report.md)。

## 7. v0.4 软件执行层

src/encore 下 core、adapters、orchestrator、storage、skills、cli 分别负责制度状态、真实平台差异、程序执行、事件/检查点、v0.3 复用和用户命令。没有新增研究角色。默认顺序运行两个独立上下文，复制相同基线；联合/指定复核有真实前置贡献依赖。两平台 CLI 可编程时 AUTOMATED，否则 HYBRID；Mock 模式独立标合成。

任务结果经统一 JSON envelope 校验、正式冻结与 SHA-256 后才计入状态。状态 journal 是提交依据，case.json 是原子更新视图。CLI 完整生命周期、错误恢复、原生/人工边界见 [运行器](orchestrator.md)、[适配器](platform-adapters.md)。
