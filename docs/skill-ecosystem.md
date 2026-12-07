# 专业 Skills 生态与接入评估（v0.3 调查，v0.4.1 接口）

v0.3 调查日期：2026-12-07，本次未重新拉取上游。通过 GitHub 连接器实际读取两个仓库的根目录、递归文件树、README 和全部 SKILL.md；没有安装、激活或执行它们。候选完整原文名称/description、来源、资源目录、领域/阶段/能力分析见 [候选注册表](../.agents/skills/encore/config/skill-registry.yaml)。

## 1. 实际项目与方法

[CCF-A Skills](https://github.com/mikubaka88/CCFA-Skills) 调查时有 **18 个 Skill 包**，直接位于仓库根；另有 ccf-latex-templates 等相邻资源，不能把普通目录算成 Skill。读取 README、18 份入口、Common 的 routing/handoff/privacy/artifact references、Codex 安装文档及 check_sources.py 的代表代码。专业职责由产物划分，description 写触发与相邻能力边界；所有家族任务先 Humanization、再 Common，然后按任务加载专家。共享规则与专业 references 分开，脚本和模板只在相关任务中使用。ENCORE 借鉴职责边界与渐进加载，不引入其研究编排层接管 科研协作。

[Nature Skills](https://github.com/Yuan1z0825/nature-skills) 调查时 skills/ 下有 **25 份 SKILL.md**：24 个用户工作流及 1 个 nature-shared 内部支持包；README 的 24 技能计数不含 shared。读取全部入口、reader/statistics 的 manifest.yaml、shared 的 research-compliance reference 与 check_consistency.py 代表代码。它按阅读、写作、统计、引文、图片/文稿输出等任务分包，许多入口通过 manifest 的 always_load、axes、on_demand 加载 static/core、动态片段或共享 core；不是所有文件都叫 references。每个工作流依实际输入选择，不能把名称前缀解读成研究领域保证。

源文件树观察版本：CCF-A `1789695887b62e2a04226e26ff5e127ec6212625`，Nature `497aced63d4e31d4f433c63ba28fd5d217e3378e`。README/入口通过当时 main 地址读取；这些版本标识用于来源定位，不是本地安装或完整安全审查证明。外部项目仍可能更新，实际使用时检查当前所选版本。

## 2. 候选清单

以下能力/领域/阶段是 ENCORE 根据实际入口作出的接入分析。完整 description 保留在候选注册表；未把外部指令复制进 ENCORE。所有条目的本机安装状态均为 **未安装/未确认安装，NOT_INSTALLED**，信任为 REVIEW_REQUIRED；两平台只具备基于开放格式的适配可能，**均未实际调用**。非候选执行能力的共享/维护包仍登记，以追踪依赖。

| 实际名称 | 类别 | 适用能力与领域 | 建议用途/边界 |
|---|---|---|---|
| `ccf-common` | 共享/维护 | 共享/维护；computer science | 家族前置；不是额外 Agent |
| `ccf-experiment-designer` | 实验研究 | Experimental Design、Ablation Study、Benchmark Evaluation；computer science | Independent Research, Cross Review, Follow-up Research, Human Review, Post-Decision |
| `ccf-humanization` | 共享/维护 | 共享/维护；computer science | 家族前置；不是额外 Agent |
| `ccf-idea-optimizer` | 创新研究 | Idea Generation、Idea Optimization、Hypothesis Generation；computer science | Independent Research, Follow-up Research, Post-Decision |
| `ccf-idea-reviewer` | 创新研究 | Idea Optimization、Paper Review；computer science | Independent Research, Cross Review, Follow-up Research, Research Synthesis, Human Review |
| `ccf-integrity-auditor` | 文献/知识 | Citation Analysis、Paper Review；computer science | Independent Research, Cross Review, Follow-up Research, Research Synthesis, Human Review |
| `ccf-literature-monitor` | 文献/知识 | Research Survey、Literature Review；computer science | Independent Research, Follow-up Research, Post-Decision |
| `ccf-literature-searcher` | 文献/知识 | Literature Review、Research Survey、Citation Analysis；computer science | Independent Research, Cross Review, Follow-up Research, Research Synthesis, Human Review, Post-Decision |
| `ccf-paper-reviewer` | 科学交流 | Paper Review；computer science | Cross Review, Research Synthesis, Human Review, Independent Research, Follow-up Research |
| `ccf-paper-to-exemplar` | 科学交流 | Paper Reading、Scientific Writing；computer science | Independent Research, Research Synthesis, Post-Decision |
| `ccf-paper-writer` | 科学交流 | Scientific Writing、Research Reporting；computer science | Independent Research, Follow-up Research, Research Synthesis, Post-Decision |
| `ccf-pipeline-orchestrator` | 共享/维护 | 共享/维护；computer science | 只参考技术任务拆解；不得接管 科研协作、自动最终决定或新增 Agent |
| `ccf-project-scaffolder` | 算法/工程 | Reproducibility；computer science | Independent Research, Follow-up Research, Post-Decision |
| `ccf-rebuttal-writer` | 科学交流 | Scientific Writing、Research Reporting；computer science | Follow-up Research, Research Synthesis, Post-Decision |
| `ccf-research-engineer` | 算法/工程 | Python Development、Algorithm Design、Debugging、Reproducibility；computer science | Independent Research, Cross Review, Follow-up Research, Human Review, Post-Decision |
| `ccf-skill-forger` | 共享/维护 | 共享/维护；skill maintenance | 家族维护；不作为科研任务能力 |
| `ccf-submission-checker` | 科学交流 | Paper Review、Reproducibility；computer science | Research Synthesis, Post-Decision |
| `ccf-visual-composer` | 科学交流 | Figure Generation；computer science | Independent Research, Follow-up Research, Research Synthesis, Human Review, Post-Decision |
| `nature-academic-search` | 文献/知识 | Literature Review、Citation Analysis、Research Survey；general research | Independent Research, Cross Review, Follow-up Research, Research Synthesis, Human Review, Post-Decision |
| `nature-citation` | 文献/知识 | Citation Analysis、Literature Review；Nature/CNS literature | Independent Research, Cross Review, Follow-up Research, Research Synthesis, Human Review |
| `nature-data` | 科学交流 | Research Reporting；data availability | Research Synthesis, Post-Decision |
| `nature-downloader` | 文献/知识 | Paper Reading；general research | 仅合法获取；机构浏览器/接口权限单独确认 |
| `nature-experiment-log` | 实验研究 | Research Reporting、Reproducibility；experimental research | Independent Research, Follow-up Research, Human Review, Post-Decision |
| `nature-figure` | 科学交流 | Figure Generation；general research | Independent Research, Follow-up Research, Research Synthesis, Human Review, Post-Decision |
| `nature-image2ppt` | 科学交流 | Research Reporting；presentation reconstruction | Research Synthesis, Post-Decision |
| `nature-literature-pipeline` | 文献/知识 | Literature Review、Research Survey；general research | 仅选文献子任务；定时推送/外发层本次不启用 |
| `nature-paper-card` | 文献/知识 | Paper Reading；general research | Independent Research, Cross Review, Follow-up Research, Research Synthesis, Human Review |
| `nature-paper-to-patent` | 科学交流 | Scientific Writing；patent drafting | Post-Decision |
| `nature-paper-trans` | 文献/知识 | Paper Reading；general research | Independent Research, Cross Review, Follow-up Research, Research Synthesis, Human Review, Post-Decision |
| `nature-paper-xray` | 文献/知识 | Paper Reading、Mathematical Reasoning；general research | 单篇推导理解，不是通用数学证明器 |
| `nature-paper2ppt` | 科学交流 | Research Reporting；general research | Research Synthesis, Post-Decision |
| `nature-paper2word` | 科学交流 | Scientific Writing、Research Reporting；manuscript formatting | 依赖单独的 md-to-word 导出引擎 |
| `nature-polishing` | 科学交流 | Scientific Writing；general research | Independent Research, Follow-up Research, Research Synthesis, Post-Decision |
| `researchwrite` | 科学交流 | Scientific Writing、Research Reporting；research proposals | 目录是 nature-proposal-writer，调用名须核实 |
| `nature-reader` | 文献/知识 | Paper Reading；general research | Independent Research, Cross Review, Follow-up Research, Research Synthesis, Human Review |
| `nature-ref-verifier` | 文献/知识 | Citation Analysis；general research | Independent Research, Cross Review, Follow-up Research, Research Synthesis, Human Review |
| `nature-response` | 科学交流 | Scientific Writing；general research | Follow-up Research, Research Synthesis, Post-Decision |
| `nature-reviewer` | 科学交流 | Paper Review；general research | Independent Research, Cross Review, Follow-up Research, Research Synthesis, Human Review |
| `nature-rockmech` | 科学交流 | Scientific Writing、Paper Review；rock mechanics、mining engineering | 岩石/采矿工程期刊，入口明确不面向 Nature 系列 |
| `nature-shared` | 共享/维护 | 共享/维护；general research | 只按其他 Skill 指向加载共享片段 |
| `nature-social-science` | 创新研究 | Idea Generation、Literature Review、Theoretical Modeling；social science | Independent Research, Cross Review, Follow-up Research, Research Synthesis, Post-Decision |
| `nature-statistics` | 实验研究 | Statistical Analysis；general research | 默认统计报告审查；计算新分析需真实数据和明确任务 |
| `nature-writing` | 科学交流 | Scientific Writing；general research | Independent Research, Follow-up Research, Research Synthesis, Post-Decision |

## 3. 推荐接入

按当前科研任务选少量候选，不全量复制/安装。CCF-A 专家通常需要 ccf-humanization 与 ccf-common，LaTeX 等资源保留上游相邻位置；Nature 依各自 manifest、static 与 nature-shared 的实际引用保留依赖。复制单个 SKILL.md 会丢资源。基础研究没有被发现的通用数学证明 Skill 时，应报告能力缺口，不能把 Paper Xray 或领域模型能力虚构成证明器。

Codex 的上游安装说明存在 ~/.codex/skills 或 CODEX_HOME 路径；当前官方本地发现目录是 ~/.agents/skills，且本会话确有其他宿主提供位置。应先核实实际会话加载，再选择目的地，不能照旧脚本全局同步。CCF-A 的实际 Codex 安装说明见 [上游 CODEX.md](https://github.com/mikubaka88/CCFA-Skills/blob/main/docs/getting-started/CODEX.md)；Nature 的安装/共享依赖见 [上游 README](https://github.com/Yuan1z0825/nature-skills/blob/main/README.md)。

Antigravity 应以自己的目录与工具机制安装完整包，不能把上游针对 Codex 的同步脚本当成通用安装器。跨平台兼容还取决于 Python/R、浏览器、MCP、图片生成、文稿引擎及共享资源。详见 [平台适配](../.agents/skills/encore/references/platform-compatibility.md)。本次只给操作规范，未安装依赖或修改平台配置。

安装需用户以后明确授权。授权安装后，在各自真实安装根重新运行发现、基本检查、主机可见性确认和逐平台注册；以实际 frontmatter 名称调用，再各自登记输出。安装前的外部 checkout 可用 --scope external 扫描，仅作为候选。

## 4. 兼容与信任注意事项

- CCF-A 多个入口使用嵌套 metadata.ccf_skill_controls；开放规范的 metadata 是字符串映射，严格验证与实际宿主接受情况需要分别核实。不能仅因仓库有 .codex-plugin 就声称所有宿主均兼容。
- Nature 的 proposal 目录声明 name=researchwrite，和标准的目录同名要求不同；按上游实际选择器确认，不虚构 $nature-proposal-writer 调用成功。Nature Paper Xray 不等于自动验算数学结论。
- 共享 Common 的协作/原位更新规则、外部研究编排与 ENCORE 的固定两角色、提交冻结及人类最终决定可能出现具体操作冲突；按本项目授权与协作规则限定适用，不自动否定整个专业方法。Nature 文献流水线涉及 cron/消息平台，未获当前授权不得部署或外发。
- 代表脚本显示 CCF source checker 使用 PyYAML/可选网络检查，Nature consistency checker 使用标准库。仅检查这些代表文件不能代表全部脚本无额外依赖；文稿导出、绘图、下载、机构访问仍需逐项检查。
- 这里完成的是生态发现与适用性评估，**未完成全部外部 references/scripts/assets 的逐文件安全审查**。所以候选保持 REVIEW_REQUIRED，不能自动执行、自动信任或宣称科研结论有效。实际选择时按 [基本检查](../.agents/skills/encore/references/skill-governance.md) 覆盖拟用包与依赖。

