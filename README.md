# ENCORE-Skills
一个让CodeX和Antigravity相互映证共同协作的skills

---

## ENCORE v0.4

**Exploration, Novelty, Collaboration, Oversight, Review & Evaluation**

ENCORE 是遵循 Agent Skills 开放标准的跨平台科研 Skill，以 **RJF — Research Judicial Framework** 组织研究、证据、双向审查和人类裁决。

v0.4 新增可运行的双平台调度器。无需安装全局命令，从仓库根用 Python 3.11+：

```powershell
python -X utf8 encore.py doctor
python -X utf8 encore.py case --help
python -X utf8 encore.py case create --spec spec.json --mock --human "你的姓名" --statement "执行合成流程测试"
```

完整命令链见 [案件运行](docs/case-execution.md)、[CLI](docs/cli.md)、[Orchestrator](docs/orchestrator.md)。支持创建、平台检查、独立侦查、双向检察、半提交/齐提交/统一解封、逐轮人类指定的补充、A/B 联合、指定者卷宗、人类审理/裁决、归档导出、失败重试和中断恢复。Mock 仅模拟，不调用真实 AI；真实原生执行由 --execute 明确开启。

**本机推荐 HYBRID**：已核实 Codex CLI 0.159.2 的非交互 flags；安装了 Antigravity 桌面应用，但未找到独立 agy Agent CLI。Carbon 任务导出到真实 Antigravity 执行后人工提交，需先声明该平台会话实际可用。缺平台时暂停，不能一方代替另一方。详见 [平台能力报告](docs/platform-capability-report.md) 和 [适配说明](docs/platform-adapters.md)。

运行器只分发清单材料、冻结原件并拒绝未解封材料接口访问，标为**程序性隔离**；没有宣称 OS 强安全隔离。重要文件 SHA-256 用于完整性，科研证据和人类裁决仍按原制度处理。

| 角色 | 固定平台 | 职责倾向 |
|---|---|---|
| Carbon | Google Antigravity | 独立科研调查、创新探索、新假设、跨领域构想 |
| GPT | OpenAI Codex | 独立科研调查、理论/数学分析、科学审查、证据验证 |
| 人类 | — | 指定研究与程序安排，主持审理，拥有唯一最终裁决权 |

只有 Carbon 与 GPT 两个 Agent。双方都能创新、都须接受审查；角色按平台绑定，换底层模型不换角色。模型可获取时逐次登记，两平台同模型如实披露。

### RJF 如何运行

1. **侦查**：同一案件材料，默认双方独立研究；双方正式提交后才交换。
2. **检察**：双向独立审查；自己的检察报告提交前不看对方意见，同轮双方都提交并冻结后统一解封。检察没有终止研究方向的权力。
3. **补充侦查与庭前准备**：补充无固定轮数上限，每轮记录进展，由人类选择继续、指定调查、共同探索或进入庭前。人类指定 Carbon/GPT 起草卷宗；未指定就等待。
4. **审判**：人类阅读原件、质证并作最终裁决。AI 只提供材料和分析。

v0.2 正式纳入七项制度：平台不可用即暂停、补充无固定上限、人类指定起草、共同探索 A/B 模式、人类程序豁免、检察提交隔离与统一解封、平台绑定身份。详见 [治理规则](.agents/skills/encore/references/governance.md)。

- **共同探索**默认 A：先独立后联合；人类明确要求可用 B 直接联合，记录省略的程序，成果标为 `JOINT_EXPLORATION`。已有独立侦查/检察无需重做。
- **程序豁免**须记录规则、原因、范围、授权人/时间、独立性及可靠性影响，最终卷宗全部披露；不允许造假、冒名、改原件、隐瞒反证或 AI 终审。
- **平台故障**进入 `SUSPENDED_PLATFORM_UNAVAILABLE`，只整理/备份/检查已有材料，恢复回原节点，禁止一方替另一方完成研究或检察。

### 在两平台使用

Skill 本体是 [.agents/skills/encore/SKILL.md](.agents/skills/encore/SKILL.md)，本仓库只维护一份规则。
Codex 扫描仓库中的 `.agents/skills`；Antigravity 当前也默认该目录并兼容旧 `.agent/skills`。两者均可在对话中明确要求“使用 ENCORE”。依据：[OpenAI 官方文档](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)、[Antigravity 官方文档](https://antigravity.google/docs/skills/)（2026-12-07 核实）。

先在各自平台确认发现了实际 Skill，再使用独立会话与工作目录，由人类受控交换。完整操作见 [上手指南](docs/getting-started.md)，包括提交等待、解封、暂停恢复和人类裁决。用于其他科研项目时，由人类自行选择是否复制 Skill；本次没有安装全局 Skill 或修改其他项目。

### 调用专业 Skills

v0.3 提供 Python 标准库工具，完成只读发现、注册、任务匹配、基本审查与调用记录检查。双方根据实际科研任务选择文献、创新、数学、算法/工程、实验或科学交流能力；同一 Skill 可被双方用于不同目的，各自留痕。

```powershell
python -X utf8 .agents/skills/encore/scripts/discover_skills.py --output discovery.local.json
python -X utf8 .agents/skills/encore/scripts/generate_registry.py --discovery discovery.local.json --output registry.local.json
python -X utf8 .agents/skills/encore/scripts/validate_skill.py <所选Skill目录> --output review.local.json
python -X utf8 .agents/skills/encore/scripts/route_skills.py --registry registry.local.json --request task.json --output routing.v1.json
```

示例输出用新文件名；在私有工作目录保存本机清单和任务数据。默认扫描项目与各平台用户目录，可用 --sources 或 --root/--platform 配置额外路径。补充能力标签、实际会话可见性、基本审查与依赖确认后才产生 READY 路由，详见 [发现与注册](.agents/skills/encore/references/skill-discovery.md)、[任务请求格式](.agents/skills/encore/references/skill-routing.md)。缺失、待激活、不兼容、失败均如实记录；允许自身能力替代并注明“未调用外部 Skill”。

Carbon 在 Antigravity、GPT 在 Codex 分别加载真实 Skill，遵守各自平台目录/界面语法，参见 [平台兼容](.agents/skills/encore/references/platform-compatibility.md)。路由工具不启动平台或执行外部脚本。实际尝试使用 [调用模板](.agents/skills/encore/templates/skill-invocation-record.md) 与 skill_invocations.py 记录名称、角色/平台、时间、案件/阶段、目的、输入、输出、成功与验证状态；按预期调用 ID 检查缺记录。产出先待 Evidence 审查，成功与 TRUSTED 都不代表结论正确。

已实际检查 CCF-A 的 18 个包与 Nature 的 25 个入口（含共享包），[生态评估](docs/skill-ecosystem.md) 给出完整候选清单、领域/阶段/依赖与接入建议；[候选注册表](.agents/skills/encore/config/skill-registry.yaml) 记录原文元数据，全部 NOT_INSTALLED / REVIEW_REQUIRED。用户以后明确安装选定完整包及共享依赖后，各平台重新发现、审查、确认可见，再按实际名称调用。当前没有安装这两个仓库。

外部 Skill 不得接管两角色、提前读未解封材料或作人类最终裁决。基本检查和冲突处理见 [Skill 治理](.agents/skills/encore/references/skill-governance.md)；详细执行/日志见 [Skill 调用](.agents/skills/encore/references/skill-invocation.md)。

### 仓库结构

```text
.agents/skills/encore/
  SKILL.md        # 精简入口
  references/     # 七项治理与七模块（Core/Orchestrator 合写）
  templates/      # 十种统一文书（含路由和调用记录）
  config/         # 六类能力、逐平台来源、43 项外部候选元数据
  scripts/        # 发现、注册、路由、基本审查、调用记录；无调度器
  tests/          # 原15行为用例、自动化脚本测试、结构检查、验证记录
src/encore/       # v0.4 本地运行器、适配、存储与 CLI
encore.py         # 无需安装的本地命令入口
tests/            # 运行器/适配/人工交接/CLI Mock 测试
docs/             # 架构、上手、生态评估与历史报告
docs/history/     # v0.1、v0.2 开发前快照
scripts/          # 包内工具与验证入口说明
AGENTS.md         # 仓库开发规则
CHANGELOG.md      # 版本变化
TODO.md           # 已决事项、待决定问题和待实测项
```

### 已完成与当前限制

**已完成**：v0.4.0 运行器与 CLI、七模块、21 状态与七项制度、十份模板；原 v0.3 发现/注册/匹配/记录功能与 43 外部候选继续复用。原 15 个行为用例、Skill 自动化测试和新的双平台 Mock/CLI 测试均保留。

**人工与平台事项**：HYBRID 的平台内操作和返回来源确认仍由人类完成；真实 CLI 的认证、网络、工具能力与沙箱尚未用科研任务验证。没有文件 ACL/加密封存或自动裁决程序；共享目录、禁读清单和校验值不能强制阻止读取。

**验证范围**：本机实际 help/版本与安装文件检查，Mock 全流程、普通子进程超时控制和本地结构验证；没有真实 AI 科研调用。实际测试与 A–F 边界见 [v0.4 开发报告](ENCORE_v0.4_Development_Report.md)、[v0.4 测试报告](docs/v0.4-test-report.md)。外部包完整审查与科学验证仍按具体研究执行；没有自动安装、可视化管理或自动发布。

```powershell
python -X utf8 .agents/skills/encore/tests/check_structure.py
python -X utf8 -m unittest discover -s .agents/skills/encore/tests -p 'test_*.py' -v
python -X utf8 -m unittest discover -s tests -v
```

本次更新前已有未提交工作，28 个原始文件保存在 [v0.1 快照](docs/history/v0.1-working-tree.zip)。未自动提交、推送、发布或安装。
v0.3 开发前的 43 个文本文件另存 [v0.2 快照](docs/history/v0.2-pre-v0.3-working-tree.zip)，保留原有历史 ZIP；本次没有修改案件记录。
v0.4 开发前 68 个文件另存 [v0.3 快照](docs/history/v0.3-pre-v0.4-working-tree.zip)；未重置未提交工作、安装全局工具、改其他科研项目、提交或 Push。
