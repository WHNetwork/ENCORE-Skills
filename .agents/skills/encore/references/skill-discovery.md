# 专业 Skill 发现与注册

本文件是 [Skill Router](skill-routing.md) 的发现操作说明；平台路径见 [platform-compatibility](platform-compatibility.md)。发现不激活、不执行外部脚本。

## 1. 扫描

在研究工作目录运行 ENCORE 包内的 `scripts/discover_skills.py`。默认读取包内 `config/platform-sources.yaml`，扫描当前目录至 Git 根之间的项目 Skills 与配置的用户目录。配置和结果采用 **JSON 语法的 YAML 子集**，用 Python 标准库读取；不要改成任意 YAML 语法。自定义配置的相对路径以配置文件所在目录为基准；`--root` 以启动目录为基准。

```powershell
python -X utf8 .agents/skills/encore/scripts/discover_skills.py --output discovery.local.json
python -X utf8 .agents/skills/encore/scripts/generate_registry.py --discovery discovery.local.json --output registry.local.json
```

`--root <目录> --platform codex|antigravity --scope project|user|external|custom` 可追加只读目录。外部 checkout 必须用 `external`。不扫描整个磁盘或完整案件目录；根目录由操作者提供，不让外部 Skill 指定禁读材料。插件缓存、管理员路径、远程环境、CODEX_HOME 定制路径需要从当前平台清单确认后显式加入配置；缓存存在不证明插件已启用。

结果逐项提取 name、description、SKILL.md 绝对路径、source/scope、supported_platforms、逐平台 availability、references/scripts/templates 存在性及依赖声明。不同来源的同名 Skill 保留不同 ID；链接目录按实际目标扫描并停止循环。遇到缺目录记 `NOT_FOUND`；损坏/不支持的元数据记诊断，不猜名称或可用性。扫描读取 SKILL.md 以提取必要依赖说明，配套脚本只检查存在，不导入或执行。

Frontmatter 提取器支持普通/单双引号标量、续行、`>`/`|` 多行 name/description/compatibility/license；复杂 YAML 特性须人工审查，不声称实现完整 YAML 或完整 Agent Skills 验证器。嵌套 metadata 在发现阶段不解释。基本审查工具另核对名称与目录一致性。

## 2. 注册表

包内 `config/skill-registry.yaml` 是 **43 项外部候选元数据**，不是本机安装清单。每项包含用户要求的 11 个登记字段，以及能力类别、资源目录和检查来源。完整原文 description 在表中；研究领域、阶段及能力标签是 ENCORE 的分析，可随任务修正。`support` 是共享/维护包标记，不新增第七种科研能力；这类包只作为依赖加载。

本机清单由发现结果生成，保存在本方私有工作目录，避免把本机路径或未释放研究内容提交公共仓库。根据实际说明补充 `research_domains`、`applicable_stages`、`intended_capabilities`；六类能力见 `config/skill-categories.yaml`。未能确认适用范围时不要凭名称标成通用能力。

`generate_registry.py --previous registry.previous.json` 只保留相同 ID 的描述性分类，不沿用旧可用性、依赖确认或信任。新一轮实际使用需根据当前会话可见性与基本审查补充 `--confirmations confirmations.json`：

```json
{
  "confirmations": [{
    "id": "从 discovery 复制完整 ID",
    "platform": "codex",
    "availability": "AVAILABLE",
    "reference": "当前会话实际 Skill 清单或选择器记录",
    "trust_status": "TRUSTED",
    "review_reference": "本次基本审查记录路径及覆盖范围",
    "dependencies": {"status": "SATISFIED", "declarations": [], "reason": "本平台依赖已核实，无额外依赖时也写明"}
  }]
}
```

确认数据只登记已经发生的检查，不能通过填字段伪造事实。依赖确认按平台保存至 `dependencies.by_platform`。同一 Skill 在 Codex 可用不使 Antigravity 自动可用；外部候选不能直接确认为已安装，需先由用户另行安装，再以真实安装根重新发现。

## 3. 可用性与信任分开

| availability（逐平台） | 含义 |
|---|---|
| NOT_INSTALLED | 外部候选，未发现本平台安装 |
| DISCOVERED_NEEDS_ACTIVATION | 文件已发现，当前会话加载/启用尚未确认 |
| AVAILABLE | 有本平台当前可见性记录；仍需依赖、权限、信任与阶段检查 |
| INCOMPATIBLE | 当前平台/工具要求不满足 |
| DISABLED | 平台显式禁用 |

信任采用 TRUSTED、REVIEW_REQUIRED、INCOMPATIBLE、BLOCKED，含义与检查步骤见 [skill-governance](skill-governance.md)。未登记的平台不被视为可用；找不到整个根目录时诊断记录缺失来源，不伪造 Skill 条目。

所有工具默认输出 stdout；`--output` 仅新建文件，已有文件会失败，使用新版本名称。没有自动安装、更新或覆盖功能。
