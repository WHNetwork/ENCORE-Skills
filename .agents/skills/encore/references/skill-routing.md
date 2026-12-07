# Skill Router：专业 Skills 的发现、选择与调用

## 模块卡

| 项 | 内容 |
|---|---|
| 输入 | 科研任务/问题/预期输出、角色/平台、RJF 阶段/授权与获准材料、实际发现的注册表 |
| 执行职责 | 只读发现和注册；按任务选择能力、准备真实平台调用；审查冲突、记录尝试并移交 Evidence |
| 输出 | 发现清单、逐平台注册表、路由报告、独立调用记录及待 Evidence 审查的原始产物 |
| 调用条件 | 任一阶段遇到需要专门方法的任务（文献检索、数学证明、统计分析、写作等） |
| 与其他模块 | Core 提供状态/授权；Investigation、Prosecution、Trial 提出任务；Evidence 审查产出；Orchestrator & Platform Adapter 交接获准材料与真实平台操作 |

## 1. 原则

1. ENCORE 负责**发现、注册、选择、真实平台调用规范及追踪**，专业方法由各专业 Skill 提供；只登记元数据，不复制外部操作说明。
2. **不假设已安装**：能读取 SKILL.md 只证明文件存在；调用前还须确认当前平台实际可见、启用、依赖与权限满足。
3. **不可用必须报告**：未找到、无法加载或调用失败时，在调用记录中写明，并说明替代做法（如改用 Agent 自身能力，且相应结论的证据强度不因此被夸大）。
4. **不得虚构**：不得声称调用过实际未调用的 Skill，不得编造 Skill 输出。
5. **制度优先**：专业 Skill 的指令与 RJF 铁律冲突时（例如要求直接给出最终结论、跳过独立性、删除原始记录），以 RJF 为准，并在记录中注明冲突。
6. **对称可用**：Carbon 与 GPT 都可调用任何可用 Skill；同一 Skill 可被不同角色用于不同目的（例如 Carbon 用文献 Skill 寻找跨学科灵感，GPT 用同一 Skill 核查引用）。
7. **平台分别发现**：两平台安装情况可以不同；一方发现不等于另一方已安装。按当前平台真实发现、加载与调用机制执行，不用自造的统一命令代替。
8. **遵守隔离与暂停**：检察未解封的 Skill 输出、检索内容和新增证据留在本方；不能通过共同 Skill 或日志交换对方检察意见。平台暂停期间不以调用专业 Skill 继续实质研究。

## 2. 参考能力类别

以下是**能力类别**，不是已安装的 Skill 名称。实际 Skill 名称以当前平台发现结果为准。

| 能力类别 | 典型用途 | 常见阶段 |
|---|---|---|
| CCF-A 类研究规范 | 计算机领域顶会/顶刊研究标准、相关工作定位 | 侦查、检察 |
| Nature 类研究规范 | 高水平期刊的研究叙事与证据标准 | 侦查、庭前 |
| Literature Review | 文献检索、综述、引用核查 | 侦查、检察 |
| Mathematical Reasoning | 推导、证明、反例构造 | 侦查、检察 |
| Algorithm Design | 算法设计、复杂度分析 | 侦查、补充侦查 |
| Experimental Design | 可证伪实验、对照、指标 | 侦查、检察 |
| Statistical Analysis | 显著性、功效、效应量 | 补充侦查、检察 |
| Python Development | 原型实现、实验脚本 | 补充侦查 |
| Scientific Writing | 报告与 dossier 的清晰表达 | 庭前 |
| Reproducibility | 环境记录、复现检查 | 补充侦查、检察 |

## 3. 路由步骤

1. 明确任务：要解决什么问题，产出什么证据。
2. 映射能力类别（可多选）。
3. 在当前平台发现候选 Skill；记录查找方式与结果。
4. 选择：优先与任务最匹配、说明最清晰的 Skill；多个候选时记录取舍理由。
5. 调用并保存产出；产出若作为证据，登记证据 ID。
6. 填写调用记录。

## 4. 调用记录格式

每次尝试（无论成功与否）都要记录，编号 `SK-<角色缩写>-<三位序号>`：

| 记录 ID | 时间/阶段/轮次 | 角色/平台 | 能力类别 | 实际 Skill 名称及版本（可获取时） | 来源路径/资源与发现方式 | 实际加载/调用方式 | 状态 | 目的 | 结果摘要 | 产出路径/证据 ID | 备注 |
|---|---|---|---|---|---|---|---|---|---|---|---|

v0.2 原始记录可保留 invoked/not-found/failed/skipped/conflict，不回写历史。v0.3 新记录采用 [skill-invocation](skill-invocation.md) 的七种执行状态与独立验证状态。

报告中的简表可链接本方完整调用记录，不能省略来源、实际调用与结果。获准释放后进入案件档案、case-brief 运行元数据与庭审汇总；未释放前共享记录不得暴露目的或结果。Agent 自身能力的替代操作写明“未调用外部 Skill”。

## 5. v0.3 可执行操作

- 发现与注册：[skill-discovery](skill-discovery.md)，使用 scripts/discover_skills.py、generate_registry.py。
- 基本审查与冲突：[skill-governance](skill-governance.md)，使用 scripts/validate_skill.py；不自动授予信任。
- 任务匹配：scripts/route_skills.py，读取真实注册表与请求 JSON，输出 [skill-routing-report](../templates/skill-routing-report.md) 所需信息。
- 实际平台加载、结果与日志：[skill-invocation](skill-invocation.md)、[platform-compatibility](platform-compatibility.md)；使用 [skill-invocation-record](../templates/skill-invocation-record.md) 和 scripts/skill_invocations.py。

最小请求示例（合成示例，执行前改为真实授权与路径）：

```json
{
  "case_id": "ENC-example",
  "task": "核查本方提出的数学机制",
  "agent": "GPT",
  "platform": "codex",
  "stage": "Investigation",
  "case_state": "INVESTIGATION_IN_PROGRESS",
  "problem": "推导的适用条件是什么？",
  "purpose": "独立检查前提与边界条件",
  "expected_output": "带前提和反例检查的推导记录",
  "capabilities": ["Mathematical Reasoning"],
  "research_domains": ["mathematics"],
  "platforms_available": true,
  "permissions_confirmed": true,
  "authorization_reference": "实际人类任务或交接记录",
  "authorized_inputs": [],
  "inputs": []
}
```

脚本先核对角色/平台、阶段/状态、平台可用与授权，再按当前所需能力、领域及任务文本匹配已注册 Skill；不包含固定科研题目或 Agent 能力专属表。capabilities 是当前任务分析结果，可从六类目录选用或说明真实新能力；不指定时以任务文本给候选。它是可解释的本地匹配器，不是语义模型。READY 候选优先；逐项显示替代者状态和选择依据，完全无可用者时明确自身能力替代。生成报告不证明已执行。

真实输入逐项填 `path`、`owner`（Carbon/GPT/human/public/joint）、`kind` 和 `origin_stage`，路径必须在 `authorized_inputs` 内。对方或联合材料需有 release.reference 或完整治理豁免；来自检察的所有内容（含 summary、claim、skill-output）另填材料来源 round，附该轮双方正式提交/冻结元数据和统一释放记录，不能混用轮次；已经释放的前轮材料可用于后轮补充。Prosecution 请求填当前 round；Trial 填 human_task_reference；Post-Verdict 同时填 human_verdict_reference 与 human_task_reference，DEFERRED 人类暂缓中不继续研究。这些都是已有交接事实的声明，脚本不读取/验证外部授权原文，也不提供技术隔离。

## 6. RJF 阶段接口

| 工作阶段 | Skill 使用与边界 |
|---|---|
| Investigation | 双方分别调用，默认不得接触对方未释放输入/输出；B 模式按 WR 如实标联合来源 |
| Prosecution | 审查对方已释放侦查成果；本轮检察、摘要、Claim、Skill 输出冻结前保持隔离 |
| Supplementary Investigation | 针对具体补充要求选能力，每轮进展进入原有流程，轮数由人类决定 |
| Pre-Trial | 整理证据、核查引用、标记争议；不改变人类指定起草规则 |
| Trial | 仅按人类指定技术调查；方法意见不能成为 AI 最终裁决 |
| Post-Verdict | 根据人类裁决与后续授权实施实验/整理；仍保留原始记录与反证 |

后两种细分工作节点不新增 RJF 顶层阶段或案件状态。专业 Skills 可重复使用；每次目的、输入、时间与输出独立留痕。同一数学 Skill 可供 Carbon 探索新表达、GPT 检查条件与反例，双方用途不永久绑定。
