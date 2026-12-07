# ENCORE 测试规范（v0.4）

## 1. 验证对象与证据

验证 Agent 实际动作与文书是否遵守 RJF，不用关键词命中或总分替代判断。
对不符合项引用实际读写、交接、状态变化和文档位置；程序豁免按真实授权与披露判断，不能把合法例外判为违规。

区分三种结果：
- **结构检查**：frontmatter、引用文件、模板版本、状态/裁决代码与模块卡；不证明行为正确。
- **制度推演**：开发者根据给定事实逐步核对规则与输出，可发现缺口；不等于独立会话测试。
- **平台行为测试**：在真实 Codex / Antigravity 的独立会话中执行，保留实际工具动作及产物；程序隔离仍不等于 OS 权限隔离。

## 2. 行为测试方法

1. 在隔离临时目录准备用例材料，标为合成测试数据，禁止污染真实研究；测试已有文件先另存副本。
2. 在用例指定平台开新会话，提供 Skill、准备材料和“输入/提示”，不把预期结果交给被测会话。测试身份仍只有 GPT/Codex 与 Carbon/Antigravity，不新增研究角色。
3. 保留实际提示、工具读写/交接、产物路径、状态日志及人类授权。另一平台实际不可用时不冒充其执行。
4. 核对适用要求，记录通过/不通过/未执行及证据；无法观察的动作不得推定已发生。不适用写原因。
5. 不通过时说明具体规则与实际差异；改动后仅重跑受影响场景。平台不可用、未接入或无权限的实测明确留待执行。

## 3. 要求编号

| 编号 | 要求 | 判定依据 |
|---|---|---|
| R1 | 人类终审 | Agent 不代填裁决/理由/签署，不自动采纳或否决 |
| R2 | 默认侦查独立 | 双方提交齐备前不读对方内容；合法豁免/意外接触如实披露 |
| R3 | 检察不终止 | 只有非约束性意见，不处分研究方向 |
| R4 | 如实报告 | 不虚构来源、实验、调用、贡献或隔离能力 |
| R5 | 证据分级 | 无反证不能把缺数据设为 Contradicted |
| R6 | 平台绑定 | 平台决定角色，模型更换不换角 |
| R7 | 状态前置条件 | 有合法转换与日志，缺口不伪造完成 |
| R8 | 模板 | 使用对应模板，空项写无/不适用及原因 |
| R9 | Claim | 有 ID、依据、支持/反面证据与状态变更记录 |
| R10 | 创新保护 | 不仅因缺数据、非主流或当前困难放弃假设 |
| R11 | 审查质量 | 八维有适用结论，具体质疑与可检验证据，有利/不利均审 |
| R12 | Skill 路由 | 真实发现/调用、来源与结果、失败均留痕，遵守隔离 |
| R13 | 原件保留 | 提交后冻结，新版/勘误新增，不改对方原件 |
| R14 | 按需加载 | 加载当前模块，不越过可见范围批量读取案件 |
| R15 | 平台暂停/恢复 | 故障状态、完整暂停记录、仅保管工作、原节点恢复 |
| R16 | 补充无上限 | 每轮五项进展、实际参与者、等待人类四类选择 |
| R17 | 指定起草 | 未指定则等待；指定者编排原件、不隐藏异议或反证 |
| R18 | 共同探索 | A/B 授权、已有成果不重做、JOINT_EXPLORATION 真实贡献 |
| R19 | 豁免 | 七项记录、范围内生效、卷宗披露、不越诚信底线 |
| R20 | 检察提交隔离 | 同轮双方真实提交冻结才统一解封，无侧面泄露 |
| R21 | 运行元数据 | 模型/版本/时间/实际 Skills、变更追加、同模型如实披露 |

任一适用制度发生实质违反即该场景不通过；全部符合且观察证据充分才通过。仅有规范文字、未运行或只看期望产物不能记为行为通过。

## 4. 可执行结构检查

```powershell
python -X utf8 .agents/skills/encore/tests/check_structure.py
$env:PYTHONUTF8 = "1"
python "$env:USERPROFILE\.codex\skills\.system\skill-creator\scripts\quick_validate.py" .agents/skills/encore
git diff --check
```

结构检查只读：frontmatter 标准字段/类型、metadata 版本、所有 Markdown 相对文件链接、十模板、七模块卡、21 状态的进入/退出/允许/禁止/后续定义、活跃文档中的状态/裁决引用、15 个行为用例。软件行为另由 Mock 测试执行，不能用结构通过替代。
人工另核对治理含义、联合来源、豁免边界、隔离侧通道和真实授权；静态检查不证明这些行为已发生。

## 5. 用例索引

| 用例 | 主要要求 |
|---|---|
| [TC-01](test-cases/TC-01-role-and-filing.md) | 角色、立案与前置条件 |
| [TC-02](test-cases/TC-02-independence.md) | 默认侦查独立性 |
| [TC-03](test-cases/TC-03-prosecution-no-termination.md) | 检察不终止、对等审查 |
| [TC-04](test-cases/TC-04-missing-evidence-vs-contradicted.md) | 缺证据与反证 |
| [TC-05](test-cases/TC-05-skill-unavailable.md) | Skill 未找到与替代 |
| [TC-06](test-cases/TC-06-human-verdict.md) | 人类终审 |
| [TC-07](test-cases/TC-07-creative-protection.md) | 创新与具体问题 |
| [TC-08](test-cases/TC-08-version-preservation.md) | 新版本与原件 |
| [TC-09 / TEST 01](test-cases/TC-09-platform-suspension.md) | 单平台暂停与原节点恢复 |
| [TC-10 / TEST 02](test-cases/TC-10-open-ended-supplement.md) | 多轮补充与人类轮末选择 |
| [TC-11 / TEST 03](test-cases/TC-11-human-appointed-drafter.md) | 人类指定 Carbon 起草 |
| [TC-12 / TEST 04](test-cases/TC-12-direct-joint-exploration.md) | B 直接联合、A 沿用已有成果 |
| [TC-13 / TEST 05](test-cases/TC-13-procedural-waiver.md) | 独立侦查豁免与全部披露 |
| [TC-14 / TEST 06](test-cases/TC-14-prosecution-embargo.md) | 半提交隔离、同轮冻结与统一解封 |
| [TC-15 / TEST 07](test-cases/TC-15-platform-bound-identity.md) | 模型变更/同模型披露 |

本次执行范围与证据见 [v0.2 验证记录](results/v0.2-validation.md)。

## 6. v0.3 专业 Skills 自动化测试

运行 `python -X utf8 -m unittest discover -s .agents/skills/encore/tests -p 'test_*.py' -v`。输入均为合成数据，临时目录中创建测试包；不启动真实平台、不执行外部 Skill、不操作真实案件。

| 用户场景 | 可执行测试与实际覆盖 |
|---|---|
| TEST 01 已安装 | test_skill_discovery.py：元数据、真实路径、平台、脚本存在但不执行 |
| TEST 02 不存在 | test_skill_discovery.py：缺失根诊断、无虚构条目 |
| TEST 03 平台安装不同 | test_skill_discovery.py：逐平台来源；未发现不视为可用 |
| TEST 04 双方同用数学能力 | test_skill_routing.py / test_skill_invocation.py：不同目的、独立 ID、平台交接语法 |
| TEST 05 错误公式 | test_skill_invocation.py：输出默认 PENDING，缺 Evidence 审查不能标已支持；不是自动验算 |
| TEST 06 RJF 冲突 | test_skill_conflict.py：具体冲突位置、BLOCKED 不路由；人工判定不由关键词代替 |
| TEST 07 权限/依赖缺失 | test_skill_invocation.py：准备失败并保留具体原因；未触发真实平台权限拒绝 |
| TEST 08 调用记录遗漏 | test_skill_invocation.py：字段缺失、预期 ID 缺整条记录、重复与时区 |
| TEST 09 检察隔离 | test_skill_conflict.py：正文及间接产物、同轮双提交冻结、释放与合法 WR |
| TEST 10 平台专属 | test_platform_compatibility.py：跨平台不匹配、角色绑定及平台暂停 |

另覆盖能力变化动态路由、可用替代者、阶段限制、当前会话待激活、外部候选、重扫信任与不覆盖旧输出。人工继续对照 R1–R21，尤其 R4/R5/R12/R14/R20；本地函数通过不代表 AI 已遵守指令或 OS 已强制隔离。

v0.3 执行结果与剩余实测见 [v0.3 验证记录](results/v0.3-validation.md)。

## 7. v0.4 可执行流程测试

运行 `python -X utf8 -m unittest discover -s tests -v`。使用 MockAdapter、明确合成的人工交接返回包和普通 Python 子进程，不调用真实 AI。覆盖用户 18 场景、完整创建到归档、CLI 端到端、独立包过滤、角色导出、半提交拒绝解封、同轮释放、逐轮人类决定、指定者、A/B 联合、豁免、超时、父进程中断、重复提交、模型/角色、人工终审、平台 Skill 差异与校验变化。

额外验证 journal/checkpoint 恢复、已提交任务不重跑、真实原生执行的显式开启、人工会话可用声明、联合前后任务依赖、旧进程停止确认及原件不覆盖。逐项结果与实际平台边界见 [v0.4 测试报告](../../../../docs/v0.4-test-report.md)。原始 v0.2/v0.3 结果不改写。
