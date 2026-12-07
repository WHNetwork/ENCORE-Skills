# AGENTS.md — ENCORE v0.4 仓库开发规则

本文件面向在本仓库中工作的 AI Agent（OpenAI Codex、Google Antigravity 等）。
它约束的是**开发 ENCORE 本身**的行为；ENCORE 案件中的运行规则见 `.agents/skills/encore/SKILL.md`。

## 项目概况

- ENCORE 是一个遵循 Agent Skills 开放标准的跨平台 Skill，Skill 本体位于 `.agents/skills/encore/`。
- 核心架构 RJF（Research Judicial Framework）与两个 Agent（Carbon / GPT）已由项目所有者确定。
- 当前版本 v0.4.0：保留 v0.2 治理与 v0.3 Skill 管理，新增本地 Orchestrator、原生/人工/Mock 适配、21 状态、CLI、冻结报告和恢复日志。没有两角色之间的 OS 强制读隔离；Mock/结构测试不等于真实平台行为实测。

## 不可擅自更改的核心设计

1. 只有两个 Agent：Carbon（Google Antigravity）与 GPT（OpenAI Codex）。不得新增 Agent。
2. 人类拥有最终裁决权，不得设计任何由 AI 自动裁决的机制。
3. RJF 四阶段：侦查 → 检察 → 补充侦查与庭前准备 → 审判。
4. 默认侦查独立；检察双向且无权终止研究方向。人类明确程序豁免按治理规则记录，不能冒充独立来源或突破诚信底线。
5. 七个模块：Core、Investigation、Prosecution、Trial、Evidence、Skill Router、Orchestrator & Platform Adapter。
6. Claim 证据状态至少包括：Hypothesis、Plausible、Implemented、Tested、Reproduced、Contradicted、Unresolved；“缺乏数据”不等于“被证伪”。

对上述任何一项有疑问，写入 `TODO.md`，等待项目所有者决定。

## v0.2 已确定的制度

1. Carbon 固定绑定 Google Antigravity，GPT 固定绑定 OpenAI Codex；底层模型变化只追加运行元数据，同模型如实披露。
2. 任一平台不可用即进入 `SUSPENDED_PLATFORM_UNAVAILABLE`，只整理/备份/检查已有材料；恢复回具体中断节点，不代写另一角色。
3. 补充侦查无固定轮数上限，每轮留进展，由人类决定继续、指定调查、共同探索或进入庭前准备。
4. 卷宗由人类指定 Carbon/GPT 起草；未指定则等待，不改双方原始报告，不隐瞒反面证据、豁免或分歧。
5. 共同探索 A 默认独立后联合，B 可由人类明确要求直接联合；联合成果标 `JOINT_EXPLORATION`，不重做已完成初始程序。
6. 程序豁免记录规则、原因、范围、授权人/时间、独立性及可靠性影响，在卷宗披露；不允许造假、冒名、篡改、隐瞒实质反证或 AI 终审。
7. 检察同轮双方正式提交冻结后才统一解封；隔离涵盖摘要、Claim、证据及 Skill 产物，不声称文字约定已实现权限隔离。

细则见 `.agents/skills/encore/references/governance.md`；状态与接口以 architecture reference 为准。不要继续采用 v0.1 已被替代的临时规则。

## 开发规范

- `SKILL.md` 保持简洁：只放触发条件、角色、铁律、模块加载指引。细则写入 `references/`。
- frontmatter 只使用 `name`、`description`、`metadata` 等标准字段；`description` 不超过 1024 字符，不含尖括号。
- 每个模块规范都必须写明：输入、执行职责、输出、调用条件、与其他模块的关系（模块卡）。
- 所有文书使用 `templates/` 中的统一模板；修改模板时同步检查引用它的 references。
- 不复制专业 Skill 的内容；不声称任何专业 Skill 已安装。
- 不过度设计：未经项目所有者同意，不开发 CLI 调度器或自动化程序。
- v0.3 已授权包内 Python 标准库辅助工具；只读扫描、元数据注册、路由建议和调用记录校验不启动外部 Skill，不安装/更新/覆盖用户 Skills，不修改全局配置。新输出使用新文件，既有案件与冻结原件不改。
- v0.4 用户已明确授权仓库内双平台调度器、CLI、原子状态存储、任务包过滤和重要文件 SHA-256；不是第三个 Agent。真实调用须用户明确开启 --execute，开发验证使用 Mock，不自动安装 CLI/Skills、登录或改全局配置。
- 配置采用 JSON 语法的 YAML 子集，避免运行时新增 YAML 依赖。外部候选与本机注册分开，逐平台记录 availability，基本审查不自动授予 TRUSTED。

## 禁止操作（除非项目所有者明确要求）

- `git push`、创建远程分支或发布。
- 安装全局 Skill，或修改仓库外的文件与其他科研项目。
- 删除或覆盖已有文件的原始内容。

## 验证

修改 Skill 后至少执行：

1. 用 skill-creator 的 `quick_validate.py`（若环境中存在）校验 `.agents/skills/encore`；不存在时手动检查 frontmatter。
2. 检查 `SKILL.md` 中所有相对链接指向的文件存在。
3. 对照 `.agents/skills/encore/tests/rubric.md` 检查规则一致性。
4. 运行本次用户要求的只读结构检查：`python -X utf8 .agents/skills/encore/tests/check_structure.py`。行为未实测时如实记录，不以结构通过代替行为通过。
5. 修改 v0.3 工具时运行 `python -X utf8 -m unittest discover -s .agents/skills/encore/tests -p 'test_*.py' -v`，区分合成输入的函数/命令测试与真实 Codex/Antigravity 调用。对照私有预期调用 ID 检查记录遗漏，不宣称能发现完全未声明的执行。
6. 修改 v0.4 运行器时运行 `python -X utf8 -m unittest discover -s tests -v`。核对 18 场景、完整模拟、人工交接与中断恢复；不得反复调用真实 AI 代替自动化测试。修改状态须同步 Core 表、实现、模板和行为用例，历史执行记录不回写。
