# ENCORE v0.4.1 Development Report

日期：2026-12-07  
仓库：D:/Users/87323/ENCORE-Skills  
结果：已完成本地精简重构，保留工作区变更供用户审阅，未 commit、push 或发布。

## 开发基线与范围

开始时分支 main，HEAD 为 `4bd0c58cf16f28b10a6abea73ce73b30d11c1368`（初始化），工作树干净。已检查仓库结构、v0.4 运行器、Skill、模板、测试和文档。此次按用户 v0.4.1 请求替代旧产品组织规则，没有新增研究 Agent。

没有使用 reset、clean、stash，没有改历史快照 ZIP、旧开发报告或 tests/results 历史记录，也未接触已有研究项目数据。验证使用临时合成项目，没有在仓库保留研究状态文件。未安装 CLI/外部 Skills、登录或改变全局配置。

## 产品与协作流程

ENCORE 现在定义为通用双 Agent 科研协作与交叉验证 Skill。移除活动规范中的 RJF 产品定义、七模块组织以及 Investigation、Prosecution、Trial 等司法化模块命名。Carbon 与 GPT 平等创新和验证，不再分配固定的创新/严谨倾向。

| 对象 | 当前接口 |
|---|---|
| 项目 | project / project.json / Research Brief |
| 独立研究 | research / Independent Research |
| 交叉审查 | review / Cross Review |
| 统一释放 | release-reviews |
| 补充研究 | follow-up / Follow-up Research |
| 联合探索 | joint / Joint Exploration |
| 研究汇总 | prepare-summary / Research Synthesis |
| 人类评审 | human-review |
| 人类决定 | decision / Human Decision Record |
| 程序例外 | override / Procedure Exception |

保留固定身份 Carbon=Google Antigravity CLI、GPT=OpenAI Codex CLI；双方独立研究、双向审查、同轮双方正式提交冻结后统一释放。隔离涵盖报告、摘要、Claim、证据及 Skill 产物，未因删除文件校验而删除材料过滤。

补充研究无固定轮数，逐轮保存五项进展并等待人类指示，可指定一方或双方。A 模式复用已完成独立研究后联合；B 模式直接联合并记录省略独立预研的例外。联合贡献必须由实际参与方提交，后一方只取得已提交贡献；成果标 JOINT_EXPLORATION，不冒充两份独立发现。

汇总由人类指定 Carbon 或 GPT 整理，未指定则等待。汇总任务取得全部程序例外、证据和报告索引、人类指示及运行元数据；保留反证、分歧及原件引用。人类评审后才可采纳、拒绝、暂缓或要求继续。直接联合仍须双向审查，除非另有明确整项目 cross-review 例外。程序例外不允许造假、冒名、改原件、隐瞒实质反证或 AI 代作最终决定。

## 存储与状态精简

删除活动代码中的 hashlib、digest、SHA-256 计算，以及输入、报告、产物、检查点校验和 INTEGRITY_MISMATCH 阻断。新项目不生成 checksums.json、checkpoints 或重复的 evidence/registry.json。

project.json 成为唯一权威状态，包含任务、批次、报告版本索引、证据接收记录、人类指示、例外与决定。events.jsonl 只审计重要操作，不恢复或重建状态；中断审计尾行不能改变项目状态，之后的事件单独追加。

保留原子 JSON 替换、简单 OS 文件锁、进程超时、版本化报告和显式重试。每次尝试使用新 workspace/submission 目录，已提交原件不覆盖。正式接收将报告索引、证据接收和任务 SUBMITTED 一起提交；即使提交后的审计追加失败，也不会把已提交报告回滚成失败任务。汇总直接引用整理方原始报告，不再存一份重复汇总正文。

顶层状态由 21 个缩为 12 个：

`CREATED`、`INDEPENDENT_RESEARCH`、`CROSS_REVIEW`、`FOLLOW_UP_RESEARCH`、`JOINT_EXPLORATION`、`WAITING_FOR_HUMAN_DECISION`、`RESEARCH_SYNTHESIS`、`HUMAN_REVIEW`、`PAUSED`、`ADOPTED`、`REJECTED`、`ARCHIVED`。

运行中、失败、半提交和齐备由 task/batch 表达。恢复读取最后保存的 project.json；RUNNING 任务先由人类确认旧进程已停止，再显式 retry 未完成项，已提交项跳过。没有检查点重建、日志推演、自动附着或依据旧 PID 自动终止进程。损坏状态明确报错，旧数据不自动迁移。

| 精简指标（文本行数，含空行） | 基线 | 当前 |
|---|---:|---:|
| src/encore 全部 Python | 1539 | 1289 |
| storage.py | 169 | 128 |
| orchestrator.py | 762 | 579 |
| Skill references | 835 | 333 |
| Skill templates | 667 | 366 |
| SKILL.md | 77 | 53 |

## 原生 CLI 与运行模式

删除 ManualHandoffAdapter、HYBRID、manual_agents/manual_availability、attest/attest-platform、--manual-agent、WAITING_MANUAL、人工返回包 submit 导入及其状态、测试和文档。现在只有 AUTOMATED 与 MOCK。

AUTOMATED 真实 AI 任务须 --execute。未确认时仅返回清晰提示，不调用模型、不创建执行任务、不改变任务正式完成状态。--dry-run 保留，完全不写文件或探测平台。任一平台不可用即 PAUSED，无另一角色代写机制。

Antigravity 沿用原有适配器，优先检查 Windows 默认路径，同时支持 PATH 和显式覆盖。使用本机 help 确认的单次命令：

```text
agy -p PROMPT --output-format json --json-schema result-schema.json --sandbox
```

仅接受 JSON envelope 的 status=SUCCESS，将 response 解析为 ENCORE 结果对象，再核对身份、阶段、模板及产物。认证失败、非零退出、无效结果如实报错，保存 stdout/stderr。没有持续 stream-json 会话或跳过权限的参数。

Codex 保留非交互 exec、stdin 提示、指定工作目录、schema、output-last-message、sandbox、ephemeral、JSON 事件及超时。两个平台共享结果契约，不强行共用参数。

实际执行了双方 --version、agy --help、codex exec --help，并通过更新后的 doctor 再次探测：

| 项目 | Carbon | GPT |
|---|---|---|
| 原生程序 | C:/Users/87323/AppData/Local/agy/bin/agy.exe | C:/Users/87323/AppData/Local/Programs/OpenAI/Codex/bin/codex.exe |
| 实际版本 | 1.5.25 | codex-cli 0.159.2 |
| 必要参数探测 | 通过 | 通过 |
| doctor 推荐 | AUTOMATED | AUTOMATED |
| 认证 / 模型执行 | NOT_TESTED | NOT_TESTED |

agy 不在本次 PATH 查询结果中，默认安装路径有效。Codex 探测伴随 .codex/tmp/arg0 权限警告，版本/help 仍成功；未修改该目录权限或配置。详情见 [本机能力报告](docs/platform-capability-report.md)。

## 专业 Skill、模板与文档

v0.3 的 Discovery、Registry、Routing、Validation、Invocation 和逐平台兼容检查直接保留，运行器通过 skills.py 调用，没有第二套注册/匹配实现。仅同步 project_id、project_state、中性 stage 与 procedure_exception 契约，保留现有匹配、信任、依赖、可用性及记录检查逻辑。

43 项外部候选的 ID、name、原始 description、source 与 HEAD 基线逐项比较一致；只更新 ENCORE 适用阶段标签。候选仍为 NOT_INSTALLED / REVIEW_REQUIRED，没有自动安装、授权信任或宣称本机可用。六类能力保留。

模板为八类研究文书，加上仍被使用的 Skill Routing / Skill Invocation 两类。旧司法化模板删除，阶段指导合并为 workflow.md；旧行为定义整合为当前 18 场景及真实测试映射。README、AGENTS、TODO、CHANGELOG、docs 和 scripts 说明同步，case-execution 改为 [project-execution](docs/project-execution.md)。历史开发记录和 ZIP 保留，其旧术语不作为活动规范或当前链接检查目标。

## 实际验证结果

| 验证 | 实际结果 | 范围 |
|---|---|---|
| python -X utf8 -m unittest discover -s tests -v | 43 / 43 通过；最后一轮 47.414 秒 | Mock、合成 JSON、命令数组、本地 Python 子进程 |
| python -X utf8 -m unittest discover -s .agents/skills/encore/tests -p 'test_*.py' -v | 31 / 31 通过 | 保留的 v0.3 本地合成测试 |
| check_structure.py | 通过 | 活动链接、frontmatter、12 状态、10 模板、7 Claim 状态、43 候选、6 类能力及已删除机制静态检查 |
| skill-creator quick_validate.py | Skill is valid! | Skill 入口格式 |
| git diff --check | 通过 | 差异空白检查；没有更改全局换行配置 |
| doctor | 双平台安装和必要参数通过 | 不含认证或模型执行 |
| 历史文件差异检查 | 无变更 | docs/history ZIP、旧开发报告与 tests/results |

总计 74 项自动化测试通过。详细场景对应见 [测试规范](.agents/skills/encore/tests/rubric.md) 和 [18 场景映射](.agents/skills/encore/tests/test-cases/scenarios.md)。

测试覆盖双平台缺失分别暂停、独立输入、单边审查不能释放或经角色导出泄露、双方统一释放、多轮人类选择、A/B 联合及实际贡献依赖、指定整理方、旧汇总不能用于新轮、未完提问阻止最终决定、人类权限、原生 envelope、Codex structured output、超时、已完成去重、原件保留、唯一状态、锁与中断重试、原 Skill 全流程。

测试期间发现并修正过一处旧夹具按角色固定用途导致的断言失败；当前改为显式的不同任务目的。整合时同时修正 task.json 输入定位、新轮汇总就绪状态及直接联合后的审查前置条件。以上通过结果均来自修改后的实际执行，不把文档推演算作测试。

## 保留的限制

- 没有真实 AI 请求：账户认证、配额、网络、实际模型输出和真实平台 Skill 加载尚未验证；首次真实任务须用户显式 --execute。doctor、Mock 和结构检查不能证明这些行为。
- 两角色没有 OS 强制读隔离。运行器过滤输入、角色读取和导出，并要求 Agent 遵守范围；不能阻止本机进程主动越界读取。
- 旧项目数据保持原样，不提供自动迁移或复杂状态修复。中断进程由人类确认停止；不能安全推定旧 PID 仍属于原任务。
- 程序例外有完整记录和汇总披露，但记录本身不自动改写所有状态/过滤规则；直接执行的例外是 DIRECT_JOINT 和整项目 cross-review 例外。
- 科研 Claim 有效性、实验真实性及外部 Skill 全部依赖仍需实际审查；成功调用、TRUSTED 或采纳不自动提升证据状态。

本地工作已完成，等待用户审阅。
