# 平台发现与调用兼容性

沿用 v0.3 于 2026-12-07 保存的平台机制调查；本次未重新联网核实。依据当时读取的 [Codex 官方 Build skills](https://learn.chatgpt.com/docs/build-skills)、[Antigravity 官方 Skills](https://antigravity.google/docs/skills/) 与 [Agent Skills 规范](https://agentskills.io/specification)。这是官方机制核实；本机双平台加载行为未实测。

| 项目 | Codex / GPT | Antigravity / Carbon |
|---|---|---|
| 项目发现 | 当前目录至 Git 根的 `.agents/skills` | 当前 `.agents/skills`；兼容 `.agent/skills`，父目录规则以实际界面为准 |
| 用户目录 | 当前官方为 `~/.agents/skills`；本会话也提供 `~/.codex/skills` 内的 Skills | App/CLI/独立 IDE 的主目录为 `~/.gemini/config/skills` |
| 其他目录 | 系统内置、管理员及插件目录依当前会话；缓存不能代表启用 | CLI 另读 `~/.gemini/antigravity-cli/skills`、`~/.gemini/skills`；独立 IDE 兼容 `~/.gemini/antigravity/skills` |
| 显式调用 | CLI/IDE `$name`、`/skills` 选择；其他界面按实际选择器/明确请求 | App/CLI `/<skill-name>` 或明确请求；独立 IDE 检查 Customizations |
| 加载 | 先名称/description/路径，选中后读 SKILL.md，再按需读资源 | 先名称/description，相关时读 SKILL.md，再按需读资源 |
| 更新 | 官方说明自动检测；未出现时重启，配置禁用后按文档重启 | CLI 新增后 `/skills reload` 或新会话；其他界面先确认实际可见 |
| 平台专属工具 | `agents/openai.yaml` 的工具声明/策略需真实工具可用 | 不把 Codex MCP、插件或策略文件视为同等生效 |

Codex 支持链接 Skill 文件夹；同名不合并。Antigravity 远程会话不会继承仅本地安装；这些差异不能由磁盘扫描消除。配置列出不同来源，扫描结果不直接赋 AVAILABLE。要记录实际平台、界面、版本（不可获取时说明）、会话 Skill 清单与真实加载动作。

## 项目共享与手工安装

共享项目中保留完整 `.agents/skills/<name>/` 包，两个独立会话分别确认；不要只复制 SKILL.md。CCF-A 的共享前置、相邻模板与 Nature 的共享包也必须按上游依赖完整保留。通用格式只证明有适配基础，不能证明运行脚本、Python/R、浏览器、MCP、图片生成或导出工具均兼容。

本次不执行安装。用户以后明确要求时，先选择项目或全局目的地，再用当前平台实际支持的安装器或完整目录复制；Codex 内置 skill-installer 是一个可选入口，Antigravity 插件机制另核实。不能用 Codex 安装目录冒充 Antigravity 全局安装，也不根据上游旧安装示例覆盖本机配置。CCF-A/Nature 候选说明见仓库 docs/skill-ecosystem.md。

## v0.3 本机扫描观察（历史背景，未重新扫描）

默认配置在本工作区实际只读扫描发现 7 项本地 Skill；配置中的 Antigravity 用户目录未找到。这只说明被检查路径的状态，不说明 Carbon 平台不可用或未在其他位置安装。宿主还提供插件 Skills 清单；插件目录须用该清单显式配置，不把所有缓存递归当作启用状态。
另按本会话提供的 Data 插件根显式扫描，发现 21 份包元数据（合计 28 项本地文件记录），均保持待当前会话激活确认；目录还可能含未对本会话展示的支持包，不把这 21 份都宣称为已启用。

依赖与权限在各平台分别确认。工具不兼容时记 INCOMPATIBLE；Skill 可用但缺运行依赖/权限时记 FAILED 原因；平台整体不可用仍依 governance 进入 PAUSED。
