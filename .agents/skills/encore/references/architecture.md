# ENCORE v0.4 架构：Core 与 Orchestrator & Platform Adapter

制度依据：[governance.md](governance.md)。v0.4 在保留人工接口的基础上提供仓库内可执行 Orchestrator，运行细则见 [orchestration](orchestration.md)。Orchestrator 不是第三个 Agent。

## 1. 七模块与关系

| 模块 | 规范 | 关系 |
|---|---|---|
| Core | 本文件 §2 | 选择阶段、维护状态与授权；不替任何模块研究或裁决 |
| Investigation | [investigation.md](investigation.md) | 独立/联合研究、补充侦查 → Prosecution / Trial |
| Prosecution | [prosecution.md](prosecution.md) | 双向独立审查 → 补充要求与争议；不能终止方向 |
| Trial | [trial.md](trial.md) | 汇总原件、协助质证 → 人类裁决 → Core |
| Evidence | [evidence.md](evidence.md) | 所有阶段的 Claim、原始文件、证据与版本 |
| Skill Router | [skill-routing.md](skill-routing.md) | 按本平台实际能力调用；产出交 Evidence |
| Orchestrator & Platform Adapter | 本文件 §4 | 独立会话、材料分发、提交收集、暂停恢复与解封 |

RJF 四阶段不变；补充侦查与庭前准备同属第三阶段。程序步骤不能自动变成人类裁决。

## 2. Core

### 模块卡

| 项 | 内容 |
|---|---|
| 输入 | 人类研究请求、同一组基础材料、现有案件、平台可用性、授权与豁免 |
| 执行职责 | 生命周期、角色与运行元数据、工作模式、授权、豁免、暂停恢复、前置条件 |
| 输出 | case-brief、追加的 case-log、waiver-record、状态与恢复节点 |
| 调用条件 | 会话开始、阶段切换、平台变化、人类指示或豁免发生时 |
| 与其他模块 | 调用当前阶段模块；采纳/否决仅依据人类裁决；不替代研究和审理 |

### 2.1 立案与模式

- 由人类发起；Agent 可起草 case-brief，待人类确认后开始研究。编号 `ENC-YYYYMMDD-<slug>`，slug 为 3–5 个英文小写单词，以连字符连接。
- Carbon、GPT 获得同一已确认版本和基础材料；新增基础材料同时交双方，记录交接。
- 程序模式仍为 `standard`；科研深度另支持 STANDARD、DEEP、OPEN_RESEARCH，不因此省略制度。每项程序例外以 waiver-record 关联。
- 探索模式：`A` 默认先独立后联合；`B` 仅在人类明确要求直接共同探索时使用。未开展联合研究时写“无联合任务”。
- 执行模式：`relay` 默认人类在独立会话/目录间传递；`shared-workspace` 为共享目录的程序约定，不能保证工具无权读取。
- 同阶段默认对称任务；人类可指定单方补充调查，不要求另一方伪造一份对称报告。指定调查默认接受另一方复核；明确豁免时留痕。

### 2.2 案件状态

下表是当前状态的唯一名称与转换定义。报告有自己的提交状态，Claim 有证据状态，二者不等同于案件状态。

| 状态 | 进入条件 | 允许操作 | 禁止操作 | 退出条件 | 下一步可能状态 |
|---|---|---|---|---|---|
| `CREATED` | 人类已确认任务书与基础快照 | 准备材料、记录平台与授权 | 未确认就执行、代写另一角色 | 开始平台检查或人类直接联合指示 | `PLATFORM_CHECK` / `JOINT_EXPLORATION` |
| `PLATFORM_CHECK` | 进入侦查前检测两个实际通道 | 探测 CLI help 或核对人工会话可用声明 | 把应用启动器算作 Agent CLI、单方替代 | 两通道可用或检测失败暂停 | `INVESTIGATION_IN_PROGRESS`；恢复准备可回 `CREATED` |
| `INVESTIGATION_IN_PROGRESS` | 双平台可用、同版本任务书与材料已固定 | 各自独立研究与正式提交 | 提前交换对方成果、伪造贡献 | 双方报告实际提交冻结 | `INVESTIGATION_COMPLETED` |
| `INVESTIGATION_COMPLETED` | 两份独立报告齐备；或获准直接联合实际完成 | 释放研究包、准备双向检察 | 把联合来源称为两份独立结论 | 固定检察目标；或整个检察获明确豁免 | `PROSECUTION_IN_PROGRESS` / `PRE_TRIAL` / `JOINT_EXPLORATION` |
| `PROSECUTION_IN_PROGRESS` | 本轮研究目标/版本固定，已获准释放 | 双方独立检察、提交本方 | 读取对方本轮检察内容、摘要、Claim 或 Skill 产物 | 第一份正式报告冻结 | `PROSECUTION_PARTIALLY_SUBMITTED` |
| `PROSECUTION_PARTIALLY_SUBMITTED` | 恰有一方本轮正式报告已冻结 | 另一方继续；先交方等待 | 提前互读、旧轮凑数、覆盖原件 | 第二份同轮报告正式冻结 | `PROSECUTION_SUBMITTED` |
| `PROSECUTION_SUBMITTED` | 本轮双方均正式提交冻结，尚未解封 | 核对版本/完整性、统一解封 | 把有文件当作正式提交、单边释放 | 双方真实提交核对后统一释放事件 | `PROSECUTION_UNSEALED` |
| `PROSECUTION_UNSEALED` | 本轮双方报告同时获准读取 | 答复与争议整理，等人类下一步 | 倒改原意见、AI 终止方向 | 人类指示补充、共同探索或庭前 | `SUPPLEMENTARY_INVESTIGATION` / `JOINT_EXPLORATION` / `PRE_TRIAL` |
| `SUPPLEMENTARY_INVESTIGATION` | 人类指定本轮范围/角色，或庭审发回 | 执行独立/指定调查与默认复核，记录五项进展 | 固定轮数截止、无指示启动新一轮 | 本轮实际任务全部正式交回 | `WAITING_FOR_HUMAN_DECISION`；人类要求复检可转 `PROSECUTION_IN_PROGRESS` |
| `WAITING_FOR_HUMAN_DECISION` | 补充或后续联合本轮完成 | 展示原始进展、等待下一步 | 自动无限循环、沉默当作授权 | 明确人类继续/指定/联合/庭前/复检指示 | `SUPPLEMENTARY_INVESTIGATION` / `JOINT_EXPLORATION` / `PRE_TRIAL` / `PROSECUTION_IN_PROGRESS` |
| `JOINT_EXPLORATION` | A 已有独立成果；或 B 人类明确直接联合 | 两角色真实贡献，第二方接收第一方已交贡献 | 单方草稿冒称联合、假称来源独立 | 双方贡献齐备并记录联合索引与分歧 | 初始联合转 `INVESTIGATION_COMPLETED`；后续联合转 `WAITING_FOR_HUMAN_DECISION` |
| `PRE_TRIAL` | 检察解封或整体豁免，或人类结束本轮研究 | 整理目录、按指定角色起草、附全部豁免和反证 | 无指定者自动接任、把争议写成共识 | 起草指定缺失或指定卷宗实际完成 | `WAITING_FOR_DRAFTER` / `READY_FOR_TRIAL` / `SUPPLEMENTARY_INVESTIGATION` / `JOINT_EXPLORATION` |
| `WAITING_FOR_DRAFTER` | 庭前未指定起草方 | 等待人类指定、维护现有材料 | 先完成者自动起草或直接开庭 | 人类明确指定 Carbon 或 GPT | `PRE_TRIAL`；人类发回可转 `SUPPLEMENTARY_INVESTIGATION` |
| `READY_FOR_TRIAL` | 指定者卷宗齐备，全部程序披露索引存在 | 向人类递交确切版本 | AI 先裁决、隐瞒原件或未反馈 | 人类开始审理或要求补齐材料 | `TRIAL_IN_PROGRESS` / `PRE_TRIAL` / `SUPPLEMENTARY_INVESTIGATION` |
| `TRIAL_IN_PROGRESS` | 人类明确开始审理 | 质证、向实际角色发问、指定调查与联合 | 冒充人类作判决 | 问答归整待裁决，或明确人类决定 | `WAITING_FOR_HUMAN_VERDICT` / `SUPPLEMENTARY_INVESTIGATION` / `JOINT_EXPLORATION` / `ADOPTED` / `REJECTED` / `DEFERRED` |
| `WAITING_FOR_HUMAN_VERDICT` | 当前卷宗与质证交人类 | 补充解释、记录人类原话 | 超时自动采纳、AI 两票表决 | 实际人类裁决或继续调查/质证指示 | `TRIAL_IN_PROGRESS` / `SUPPLEMENTARY_INVESTIGATION` / `JOINT_EXPLORATION` / `ADOPTED` / `REJECTED` / `DEFERRED` |
| `SUSPENDED_PLATFORM_UNAVAILABLE` | 实际平台通道不可用，保存中断状态/任务 | 整理、备份、检查现有材料，恢复检查 | 新研究、代写、解封、实质推进 | 两通道恢复可用；保留原有人类暂缓条件 | 返回保存的状态与具体节点 |
| `ADOPTED` | 实际人类裁决采纳 | 记录采纳范围、归档 | 自动升级 Claim、AI 改判 | 人类明确归档 | `ARCHIVED` |
| `REJECTED` | 实际人类裁决否决 | 保存理由、反证与全部原件 | 删除不利材料、自动把 Claim 证伪 | 人类明确归档 | `ARCHIVED` |
| `DEFERRED` | 人类裁决暂缓或明确暂停当前程序 | 保管材料与恢复条件 | AI 自行恢复、混同平台故障 | 人类明确恢复到保存节点/指定调查，或归档 | 人类程序暂停返回保存节点；裁决暂缓可转 `SUPPLEMENTARY_INVESTIGATION` / `PRE_TRIAL` / `TRIAL_IN_PROGRESS` / `ARCHIVED` |
| `ARCHIVED` | 人类明确归档采纳/否决/暂缓案件 | 检索、引用、导出与完整性检查 | 改历史裁决/原件、自动重启 | 无；新问题另立案件 | 无 |

全局转换：除 `ADOPTED`、`REJECTED`、`ARCHIVED` 外的状态（包括 `DEFERRED`）均可因平台不可用转入 `SUSPENDED_PLATFORM_UNAVAILABLE`，已有暂缓条件一并保留。人类可明确暂停活动节点进入 `DEFERRED`；恢复须人类确认，返回保存节点，与平台故障分开。终局/归档材料仍可备份，不因平台离线重开。
无缺口不重复已完成程序；有缺口也不能靠改状态掩盖。进入常规解封必须同轮双方真实提交。

### 2.3 状态与授权记录

case-log 为只追加登记簿；当前状态以最后一条有效转换为准，case-brief 的状态是摘要。两者不一致时按记录修正摘要；日志缺失/互相冲突则报告人类，不猜阶段。

| 时间（含时区） | 旧状态 | 新状态 | 角色/平台或人类 | 触发指示/依据 | 已完成程序 | 未完成程序/下一步 | 关联文件 |
|---|---|---|---|---|---|---|---|

暂停事件在同条记录附：不可用平台、受影响 Agent、暂停时间、恢复状态、具体节点、恢复条件；恢复事件附可用性依据与时间。
授权事件保留人类原话、授权人、时间与范围。豁免引用 `waivers/WR-001.md`；轮末选择引用本轮进展；起草指定引用人类指示。
运行元数据按 case-brief 中的表逐次追加；换模型不覆盖旧行或换角色。

### 2.4 v0.1 案件的人工接续

不修改旧报告或日志。首次用 v0.2 接续时在 case-log 追加解释后的新状态：
`FILED → CREATED`、`INVESTIGATING → INVESTIGATION_IN_PROGRESS`、`SEALED → INVESTIGATION_COMPLETED`、
`PROSECUTING → PROSECUTION_IN_PROGRESS`、`SUPPLEMENTARY → SUPPLEMENTARY_INVESTIGATION`、
`PRETRIAL → PRE_TRIAL`、`IN_TRIAL → TRIAL_IN_PROGRESS`。
旧 `REMANDED` 按人类原指示进入相应研究步骤；旧 `SUSPENDED` 区分人类暂缓与平台故障；旧 `DECIDED` 按人类原裁决记为采纳或否决。
映射只解释状态，不能补造历史提交、隔离或授权；检察材料已互看则如实披露，再由人类决定后续，不声称新做出了独立检察。

## 3. 逻辑案件目录

下列是人类持有的完整档案视图，**不是允许两 Agent 随时读取的共同根目录**。relay 时本地目录仅含该角色可见部分；保密材料由人类保管至释放。已有 v0.1 路径继续保留，新增记录可沿用这些逻辑路径。

```text
encore-cases/ENC-YYYYMMDD-slug/
  case-brief.md
  case-log.md
  investigation/
    carbon/report.v1.md
    gpt/report.v1.md
    seals.md
  prosecution/
    round-001/gpt-on-carbon.v1.md
    round-001/carbon-on-gpt.v1.md
    submissions.md
  supplementary/
    carbon/report.v2.md
    gpt/report.v2.md
    round-001-progress.md
  joint/round-001/report.v1.md
  waivers/WR-001.md
  evidence/
    claims.md
    evidence-index.md
    artifacts/
  trial/
    court-dossier.v1.md
    verdict.v1.md
```

- 报告 `.vN` 递增，提交后冻结，旧版本不删不改；补充进展轮次与报告版本分别编号。
- 未释放前，本方 Claim、证据索引、Skill 输出、草稿和实验产物留在本方工作目录；共享登记簿只记无实质内容的提交元数据。释放时再把获准材料追加汇入全案索引，避免侧面泄露。
- case-log、提交登记和证据变更日志只追加。v0.4 按本次用户要求记录重要文件 SHA-256，用于冻结原件与归档完整性；不把校验值当作访问隔离或科研结论验证。
- 人类或受其指示的当前角色保管已允许其读取的材料，不新增常驻“协调 Agent”。

## 4. Orchestrator & Platform Adapter

### 模块卡

| 项 | 内容 |
|---|---|
| 输入 | 当前状态/节点、Agent 与平台映射、各自会话/工作目录、待交接文件、授权及可用性 |
| 执行职责 | 按可见范围分发任务、收集正式提交、统一解封、保存暂停恢复节点；适配实际 CLI/IDE |
| 输出 | 任务交接记录、提交/解封登记、结果文件清单、可用性与恢复记录 |
| 调用条件 | 双平台交接、提交、解封、平台中断恢复时 |
| 与其他模块 | 执行 Core 前置条件；传递 Investigation / Prosecution / Trial 原件，不改内容 |

### 4.1 平台与会话

| 平台 | 角色 | 本地 Skill 目录 | 调用与运行要求 |
|---|---|---|---|
| OpenAI Codex | GPT | 仓库 `.agents/skills/encore/` | 显式要求使用 ENCORE，或在支持的界面使用 `$encore`；独立会话 |
| Google Antigravity | Carbon | 当前文档默认 `.agents/skills/encore/`，兼容旧 `.agent/skills/` | 显式要求使用 ENCORE；先确认当前版本发现路径，再用独立会话 |

目录依据（2026-12-07 核实）：[OpenAI 官方 Skill 文档](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)、[Antigravity 官方 Skill 文档](https://antigravity.google/docs/skills/)。不假设旧版、远程会话或所有界面具有相同发现方式。
两平台 CLI 是可选执行入口，IDE 会话同样可用。启动前核实本机实际命令、版本、Skill 发现、工作目录与权限；记录真实命令或界面操作，不臆造统一 CLI 或用普通模型调用冒充 Carbon。
v0.3 的逐平台发现来源、全局路径与真实加载差异见 [platform-compatibility](platform-compatibility.md)。专业 Skill 管理脚本不是 Orchestrator，不启动、轮询或调度两个平台；路由和日志同样随本方获准材料交接。
v0.4 已获明确授权实现确定性的本地调度与任务提交；每次只向对应平台/角色交付获准输入，不自动安装、改全局权限或发布。真实 CLI 不满足能力检查时使用人工任务包，实际平台不可用仍暂停。

### 4.2 任务/结果交接接口

每次在 case-log 追加一条交接记录，包含：

| 字段 | 要求 |
|---|---|
| 案件与任务 | 案件编号、阶段/状态、具体节点、任务 ID、轮次 |
| 执行身份 | 目标角色、实际平台、独立会话标识、本地工作目录 |
| 输入范围 | 已释放文件的路径与版本、同一 case-brief 版本、允许读取清单 |
| 隔离范围 | 禁止读取清单、尚未释放文件类别、实际技术限制 |
| 预期输出 | 对应 templates 模板、结果路径/版本、交回位置与提交条件 |
| 收集记录 | 实际输出文件、作者、提交时间、完成项/缺口；不凭空补全另一方 |
| 授权与后续 | 人类原指示/豁免链接、等待事项或下一步前置条件 |

### 4.3 提交与释放登记

侦查使用 `investigation/seals.md`；检察使用 `prosecution/submissions.md`。格式统一：

| 事件（SUBMITTED / UNSEALED / CORRECTION） | 时间 | 阶段/轮次 | 角色 | 审查对象/版本 | 文件/版本 | 交付对象 | 备注（不含结论） |
|---|---|---|---|---|---|---|---|

1. 每方独立完成、正式交回报告；正式版本标 `SUBMITTED` 并冻结，登记作者、轮次、路径、版本与时间。草稿存在不算提交。
2. 独立侦查双方正式提交齐备后才释放，进入 `INVESTIGATION_COMPLETED`；B 模式如实登记联合来源与实际参与者。
3. 检察首份提交进入 `PROSECUTION_PARTIALLY_SUBMITTED`，另一方继续独立完成；双方齐备为 `PROSECUTION_SUBMITTED`，尚未解封。未齐时两边均不得互读本轮检察内容。
4. 核对同轮双方报告均已正式提交，再追加一条统一 `UNSEALED` 事件，记录释放的两份路径/版本、时间与双方接收者，进入 `PROSECUTION_UNSEALED`。
5. 释放不改原报告的“提交时”字段；后续状态由追加登记表示。修订另存新版本，并在新轮接受审查；无争议的勘误也另存附录，不覆盖原件。
6. 只能交付获准释放的文件，不对完整案件根目录批量检索/打包给 Agent。摘要、Claim、实验输出、Skill 调用结果同样受隔离约束。

### 4.4 中断

任一平台不可用按 governance 规则 01 暂停，状态保存到具体节点（例如“检察轮 2：GPT 未提交、Carbon 已冻结”）。
缺失/损坏文件列明路径与影响，保留当前合法状态，请人类补齐；不假造已完成记录。
恢复前核实平台可用及缺失项，重发仅含当前获准材料的任务包。未提交方继续，已提交方不重写。
