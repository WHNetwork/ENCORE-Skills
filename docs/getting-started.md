# ENCORE 上手指南（v0.4）

可执行入口为 `python -X utf8 encore.py`。先 doctor 检查本机原生能力，再按 [案件操作](case-execution.md) 创建 Mock 或真实 HYBRID 案件；完整命令见 [CLI](cli.md)，恢复见 [Orchestrator](orchestrator.md)。以下保留手工会话制度；运行器在启动侦查前加入平台检查节点。手工案件不自动改写为 v0.4 数据目录。

## 1. 确认 Skill 发现

仓库唯一 Skill 位于 [.agents/skills/encore/](../.agents/skills/encore/SKILL.md)。
Codex 在仓库当前目录至根目录间扫描 `.agents/skills`，可明确要求“使用 ENCORE”或在支持界面用 `$encore`。依据：[OpenAI 官方 Skill 文档](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)。

Antigravity 当前默认 `.agents/skills` 并兼容旧 `.agent/skills`；先在当前版本确认已发现 ENCORE，再明确要求使用。依据：[Antigravity 官方 Skill 文档](https://antigravity.google/docs/skills/)。
上述目录于 2026-12-07 核实；未实测本机 Antigravity。旧版/远程界面以实际发现结果与官方说明为准，不声称打开任意目录都会加载。

用于另一个研究项目时，由人类决定是否手动复制整个 encore 文件夹到项目的 `.agents/skills/`；不要只复制 SKILL.md。本文不自动安装全局 Skill、改其他项目或创建平台配置。

## 2. 准备独立会话与材料交换

- 在 Codex 开 GPT 会话，在 Antigravity 开 Carbon 会话。不能用同一平台的两次模型调用冒充双方。
- 默认 relay：两方各有独立工作目录，只放各自获准输入、本方输出；人类持有完整案件档案，按步骤释放文件。不要把完整归档根目录暴露给尚有禁读材料的会话。
- 同一个已确认 case-brief 和基础材料给双方。案件元数据记录真实平台、可获取模型/版本、运行时间、专业 Skills；未知写明，模型变化追加记录。
- 在 case-brief 记录实际隔离方式与限制。共享工作区和禁读清单不保证权限隔离；若用共享目录，不让 Agent 对整个案件批量搜索。
- CLI 与 IDE 均可作为平台入口。先核实本机实际支持的启动/加载方式，记录真实命令或界面操作；本项目没有统一 CLI、自动调度或后台同步服务。

## 3. 跑一个标准案件

1. **起草与确认立案**。在任一平台说：“使用 ENCORE，起草案件：研究问题是……，基础材料是……”。核对 case-brief 并确认立案；案件进入 CREATED，再进入 INVESTIGATION_IN_PROGRESS。
2. **双方独立侦查**。分别给各自平台同一基础材料和本方任务：“使用 ENCORE，独立侦查案件 ENC-……”。双方完成前不转述对方结论；本方 Claim、代码、证据和 Skill 输出也不提前共享。
3. **提交初始研究**。两方分别正式交回报告，填 SUBMITTED 与时间，冻结版本，登记 investigation/seals。两份齐备后才交换，进入 INVESTIGATION_COMPLETED。先完成者等待。
4. **双向检察**。分别将 Carbon 的已释放研究包给 GPT、GPT 的给 Carbon；不要把对方检察意见或其摘要放入任务包。固定本轮审查对象/版本，进入 PROSECUTION_IN_PROGRESS。
5. **收集正式检察报告**。第一份交回即冻结，案件为 PROSECUTION_PARTIALLY_SUBMITTED。另一方继续独立完成；双方齐备为 PROSECUTION_SUBMITTED，仍待统一解封。运行器记录提交事件，手工流程保留 submissions 登记。
6. **统一解封**。核对同轮双方正式报告都已提交、冻结后，追加统一 UNSEALED 事件，记录两份路径/版本、时间和接收者，一并交换，状态 PROSECUTION_UNSEALED。不要更新冻结原报告的状态字段。
7. **人类选择补充研究**。阅读检察意见，指定本轮范围/Agent；使用 SUPPLEMENTARY_INVESTIGATION。各方新版本不覆盖原件，每轮一份进展写新增证据、方案变化、已解决/未解决问题、下一轮计划。
8. **每轮人类决定下一步**。继续、指定某一方、共同探索、结束补充进入庭前准备；无固定轮数上限，无决定就等。需要复检则开新检察轮，同样先提交齐再解封。
9. **指定起草方**。进入 PRE_TRIAL 后明确说：“由 Carbon（或 GPT）起草庭审卷宗”。没有指定时是 WAITING_FOR_DRAFTER，不能让先完成者自动起草；当前平台不是指定者时交接给实际平台。
10. **核对与递交**。起草方链接双方所有报告/版本、证据、争议、全部豁免、暂停记录。另一方核对自己的原文引用并保留异议；未反馈不能写同意。材料齐备到 READY_FOR_TRIAL，递交确切版本。
11. **人类审理**。你开始审理后到 TRIAL_IN_PROGRESS，可以质证、指定调查、补证或联合探索；质证整理后为 WAITING_FOR_HUMAN_VERDICT。双方都不能替你勾选判决。
12. **有效裁决与归档**。亲自决定采纳/否决/暂缓或发回，并填写/确认 verdict。采纳 ADOPTED、否决 REJECTED、暂缓 DEFERRED；发回进入补充阶段。你决定何时 ARCHIVED，证据状态不因裁决自动升降。

## 4. 特别操作

**任一平台不可用**：立即记 SUSPENDED_PLATFORM_UNAVAILABLE，保存平台、Agent、时间、中断状态/节点、完成与未完成程序、恢复条件。只整理、备份、检查已有材料，不继续研究、不代写/代审。恢复可用后回原节点，例如“第二轮 Carbon 已交、GPT 未交”；不能借恢复跳过等待。人类暂缓仍须人类恢复。

**共同探索 A/B**：默认先各自独立再联合。明确说“直接共同探索，跳过独立预研，原因……，范围……”即可授权 B；保存指示及 WR，不必重复说“豁免”。双方实际贡献到齐才标联合完成，成果 JOINT_EXPLORATION。已有独立侦查/检察时直接沿用，不重做；B 不自动免后续检察。

**程序豁免**：明确规则、原因、范围、授权人/时间；Agent 记录独立性/证据可靠性影响并在卷宗披露。不允许虚构事实、冒名、改原件、隐瞒实质反证或 AI 最终裁决。整体检察获豁免时如实记“未执行”，不能补造双向提交/解封。

**专业 Skills**：让各平台先发现并加载真实 Skill，记录来源、调用方式、时间、结果与证据。不存在时报告 not-found，可用自身能力替代但不冒称已调用。不把另一平台的安装情况视为本方可用。

### v0.3 专业能力操作

1. 在当前研究目录运行包内 discover_skills.py，用默认或自定义 platform-sources 配置只读扫描；generate_registry.py 从结果生成本方注册表。**包内静态表是外部候选**，不能代替本机清单。
2. 根据实际 SKILL.md 为本机表补能力/领域/阶段标签。读取所选包及依赖，validate_skill.py 辅助定位操作；记录本平台当前会话可见性、基本审查和运行依赖，按 [注册说明](../.agents/skills/encore/references/skill-discovery.md) 的 confirmations 示例生成新表。
3. 创建 task.json，写任务/问题/输出、角色/平台、阶段/状态、当前授权、所需能力、逐项获准输入及来源阶段。按 [请求示例](../.agents/skills/encore/references/skill-routing.md) 用 route_skills.py 生成路由。没有 READY 候选就报告原因与替代，不假装调用。
4. 在各自平台按真实名称加载；脚本不会执行外部 Skill。填写 [路由模板](../.agents/skills/encore/templates/skill-routing-report.md)、[调用记录](../.agents/skills/encore/templates/skill-invocation-record.md)，用 skill_invocations.py record 新建机器记录，并用 validate 对照预期 ID 核对遗漏。输入与产物在本方目录，检察轮释放前不共享实质内容。
5. 输出先 PENDING；Evidence 审查推导、引用或实际测试后再登记其支持范围，不能由调用成功直接升级 Claim。

CCF-A/Nature 见 [候选评估](skill-ecosystem.md)：本次均未安装。以后由用户选择所需包及共享依赖，明确授权安装目的地后再安装，重新发现并分别确认平台兼容。当前 Antigravity 标准用户根未找到不等于平台不可用；核实实际界面/远程环境。全局目录及平台调用差异见 [平台兼容](../.agents/skills/encore/references/platform-compatibility.md)。

## 5. 检查与历史接续

```powershell
python -X utf8 .agents/skills/encore/tests/check_structure.py
python -X utf8 -m unittest discover -s .agents/skills/encore/tests -p 'test_*.py' -v
python -X utf8 -m unittest discover -s tests -v
$env:PYTHONUTF8 = "1"
python "$env:USERPROFILE\.codex\skills\.system\skill-creator\scripts\quick_validate.py" .agents/skills/encore
```

第一项依赖 PyYAML，第二项需要本机已有 skill-creator；缺少时报告，不自动安装。结构通过不能代替 [行为测试](../.agents/skills/encore/tests/rubric.md)。
旧案件仅在日志追加 v0.2 状态解释与缺口，不改旧报告或伪造隔离历史，见 [人工接续规则](../.agents/skills/encore/references/architecture.md#24-v01-案件的人工接续)。

未决问题见 [TODO](../TODO.md)，本次验证范围见 [验证记录](../.agents/skills/encore/tests/results/v0.2-validation.md)。
