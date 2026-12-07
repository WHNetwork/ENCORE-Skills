# ENCORE v0.3 开发报告

交付版本：0.3.0。日期：2026-12-07。开发目录：`D:\Users\87323\ENCORE-Skills`。本次负责开发 ENCORE 本身，没有启动研究案件或代替 Carbon 执行研究。

## 1. v0.2 实际基线与保留

开发前 Git 状态：README.md 已修改，.agents/、AGENTS.md、CHANGELOG.md、TODO.md、docs/、scripts/ 等为未跟踪内容；没有重置、清理或覆盖成 Git HEAD。实际检查了入口、七模块、治理、模板、测试与用户文档。原结构检查通过：84 相对链接、17 状态、7 模块卡、8 模板、8 裁决映射、7 Claim 状态、15 行为用例。

实际 v0.2 是制度/模板与人工交接规范；Skill Router 已有原则、能力举例和简表，但没有发现、注册或匹配执行代码。既有七项制度与两角色绑定保留，不重新设计 RJF。开发前 43 个文本文件保存在 [v0.2 原始工作区快照](docs/history/v0.2-pre-v0.3-working-tree.zip)；历史 v0.1 ZIP 保持原文件。旧报告和验证记录作为历史保留，没有修改已有案件。

## 2. 已经实现的功能

| 能力 | 实际交付与边界 |
|---|---|
| Discovery | 包内 discover_skills.py：可配置根、项目祖先、用户/平台/外部来源、元数据/资源/依赖声明、缺失/错误诊断；只读，不执行外部代码 |
| Registry | generate_registry.py：保留真实来源和逐平台状态，当前会话确认、基本审查引用、逐平台依赖；重扫仅保留描述分类，不沿用过期信任 |
| Routing | route_skills.py：按当前任务能力/领域/文本、RJF 阶段与可见性匹配；报告选择理由、预期输出与替代；有条件的本地匹配，不是语义模型 |
| Invocation interface | 真实平台加载规范、独立调用模板与失败分类；Codex/Antigravity 机制分别记载，不构造通用执行 API |
| Output tracking | skill_invocations.py：新建真实尝试记录、字段/状态/时间/重复校验、对照预期 ID 找整条遗漏；执行成功与 Evidence 验证分开 |
| Conflict/trust | validate_skill.py 只读列包内操作位置和引用覆盖缺口；四种信任状态、具体冲突记录、RJF 优先；不自动判安全或授 TRUSTED |
| Infrastructure | 六类能力、逐平台来源、43 个有来源的外部候选元数据；十份当前模板；开发/使用/生态与验证文档 |

工具与配置均在 `.agents/skills/encore/` 内，完整 Skill 包复制即可携带；根 scripts/ 仅说明入口，无重复实现。新运行工具只需 Python 标准库，配置采用 JSON 语法的 YAML 子集。输出 stdout 或排他新建文件，已有输出不覆盖。原结构测试和外部 skill-creator 校验器仍使用本机已有 PyYAML，本次未安装依赖。

主入口仍为精简 [SKILL.md](.agents/skills/encore/SKILL.md)，按需加载 [路由](.agents/skills/encore/references/skill-routing.md)、发现、调用、治理与平台细则。源代码入口与操作见 [scripts 说明](scripts/README.md)。

## 3. 参考生态与平台核实

实际通过 GitHub 连接器读取两个仓库 README、完整目录树与 **43 份 SKILL.md**，并检查代表 references、manifest 与脚本源码；没有下载整个 Skill 家族、安装或执行其脚本。

- [CCF-A Skills](https://github.com/mikubaka88/CCFA-Skills)：18 包，根目录布局，共享 Humanization → Common 前置，专业产物分工，额外相邻模板；外部编排/原位更新等规则不能覆盖 RJF。
- [Nature Skills](https://github.com/Yuan1z0825/nature-skills)：25 入口，其中 nature-shared 为内部支持包；manifest 的 always_load/axes/on_demand、static 与共享 core 组织渐进加载。proposal 的真实名称为 researchwrite；statistics 主要审查统计报告，不能假装已计算新数据。

详细领域、能力、建议阶段、兼容与安装限制见 [生态评估](docs/skill-ecosystem.md) 及 [候选表](.agents/skills/encore/config/skill-registry.yaml)。全部候选 NOT_INSTALLED / REVIEW_REQUIRED，未把 GitHub 文件当作本机安装，也未完成全部包的逐文件安全审查。

平台路径和加载依据已实际读取的 [Codex 官方文档](https://learn.chatgpt.com/docs/build-skills)、[Antigravity 官方文档](https://antigravity.google/docs/skills/) 与 [开放规范](https://agentskills.io/specification)。Codex 当前标准用户根与 Antigravity 的 App/CLI/IDE 用户根分别登记；插件/历史目录与远程界面不强行统一，详见 [平台适配](.agents/skills/encore/references/platform-compatibility.md)。

## 4. 实际验证

本机默认配置实际只读发现 **7 项本地 Skill**：find-skills、imagegen、openai-docs、review-agent、skill-creator、skill-installer、encore。只记录文件发现；没有激活 review-agent 或运行外部 Skill。配置的四个 Antigravity 用户根未找到；此结果不能推出 Carbon 平台不可用，也不覆盖未配置路径/远程安装。宿主提供的插件能力可显式加入配置再扫描。

另按本会话明确提供的 Data 插件根显式扫描，发现 21 份包元数据，合计 28 项本地文件记录；它们均仍需逐项确认本会话可见性，不把缓存支持包当作已启用能力。

自动化测试 **31 项通过**，覆盖全部 TEST 01–10 及动态匹配、重扫、逐平台依赖、已释放前轮材料、人类暂缓、只新建输出和含中文/空格路径的命令端到端流程。输入均为合成临时数据；没有执行真实 Codex/Antigravity 调用。错误公式场景检查“调用成功不自动成为已审查证据”的记录规则，并非实现自动定理证明器。

执行命令：

```powershell
python -X utf8 -m unittest discover -s .agents/skills/encore/tests -p 'test_*.py' -v
python -X utf8 .agents/skills/encore/tests/check_structure.py
python -X utf8 <本机skill-creator路径>/scripts/quick_validate.py .agents/skills/encore
git diff --check
```

最终结构、链接和校验输出见 [v0.3 验证记录](.agents/skills/encore/tests/results/v0.3-validation.md)。人工对照 rubric R1–R21：固定两角色、四阶段、17 状态、七模块、人类终审、独立侦查、检察双冻结统一解封、合法豁免、原件保留与 Claim 七状态均延续。检察正文及摘要/Claim/Skill 产物按来源阶段检查释放元数据。

## 5. 仅完成规范设计的功能

- 各平台上的真实专业 Skill 激活/执行由当前 Agent 按宿主机制操作；本地路由脚本仅生成交接信息，不负责调度或执行。
- 基本信任决定、具体冲突处置、Evidence 数学/文献/代码实质审查仍由实际研究流程完成；脚本只提供定位或记录校验。
- 独立工作目录、正式提交、冻结/解封、平台暂停恢复及人类裁决沿用人工交接接口；没有新增自动状态机或 OS 权限隔离。

## 6. 需要人工安装或配置的功能

- 用户根据研究任务选定 CCF-A/Nature 或其他专业包，另行明确项目/全局安装目的地；保留共享依赖/相邻资源，完成拟用范围的基本检查。
- 各平台分别确认当前会话可见性、运行依赖、权限及真实加载方式；插件/定制 CODEX_HOME/远程环境来源按实际清单加入配置。
- 当前角色维护能力/领域/阶段标签、真实授权和材料释放记录、实际调用记录及预期调用 ID 索引。缺失日志无法由完全未声明的调用自动推知。

## 7. 尚未完成的功能

- 真实双平台加载、专业 Skill 执行及权限/依赖失败的行为实测；既有 15 个 Agent 行为用例仍未在两个真实独立案件会话执行。
- 43 个候选的完整脚本/引用依赖审查、逐平台工具兼容试验及科研结果验证；选择后按实际任务完成，不声称全部已安全/可运行。
- 任意 YAML 特性的完整解析、自动语义检索、未知工具/依赖的自动探测，以及未声明调用的自动发现。当前工具明确报告边界。

以上不影响已交付本地管理工具的实际运行；不得把未实测能力记为行为通过。

## 8. 留给 v0.4 或另行决定

双 CLI 自动调度/交接、后台同步、UI 管理、自动安装/更新、发布和全局配置修改均未开发。技术权限隔离是否引入仍由项目所有者按真实环境决定；不添加哈希、额外角色或 AI 终审。

本次没有 git add/commit/push、远程分支或发布，没有修改仓库外文件/全局 Skills，没有安装 CCF-A/Nature，没有运行外部专业脚本。开发完成后停止，等待用户审阅。
