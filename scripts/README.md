# scripts/

v0.4 运行器从仓库根执行 `python -X utf8 encore.py --help`，实现位于 src/encore/。这是本次用户明确授权的双平台调度软件；以下 v0.3 工具说明仍有效，末尾 v0.2 限制作为历史保留。

新运行器测试：`python -X utf8 -m unittest discover -s tests -v`。真实平台能力与手工通道见 [能力报告](../docs/platform-capability-report.md)，命令见 [CLI](../docs/cli.md)。不自动安装全局命令、不调用真实 AI 做回归。

v0.3 的实际工具放在 Skill 包内，随完整包复制；没有根目录重复实现：

- `.agents/skills/encore/scripts/discover_skills.py`：只读可配置发现。
- `generate_registry.py`：注册及逐平台当前确认。
- `route_skills.py`：任务匹配与平台交接建议，不执行调用。
- `validate_skill.py`：包内基本审查定位，不自动判定可信。
- `skill_invocations.py`：实际尝试记录新建/校验与预期 ID 遗漏检测。

均用 Python 标准库，`--help` 查看参数；配置为 JSON 语法的 YAML 子集。stdout 为默认输出；输出文件只新建不覆盖。操作说明见 [发现与注册](../.agents/skills/encore/references/skill-discovery.md)、[调用追踪](../.agents/skills/encore/references/skill-invocation.md)。

运行自动化测试：`python -X utf8 -m unittest discover -s .agents/skills/encore/tests -p 'test_*.py' -v`。下面保留 v0.2 的实现边界与结构检查说明。

ENCORE v0.2 没有运行调度器、后台同步、自动解封或案件初始化程序。双 CLI/IDE 交接由人类和对应平台会话按制度执行。

本次用户明确要求可执行检查，因此在 Skill 测试目录提供只读结构检查；它不操作真实案件、不修改文件或平台配置。

```powershell
python -X utf8 .agents/skills/encore/tests/check_structure.py
$env:PYTHONUTF8 = "1"
python "$env:USERPROFILE\.codex\skills\.system\skill-creator\scripts\quick_validate.py" .agents/skills/encore
git diff --check
```

结构检查依赖 PyYAML（skill-creator 的校验器也使用它）；如环境没有，报告缺失，不自动安装。
quick_validate 命令需已有 skill-creator；没有时手动检查 frontmatter，仍检查链接与规则一致性。
结构检查覆盖文件引用、格式与定义，不执行 Agent 行为或证明访问隔离。

后续运行辅助程序、调度或强制隔离须由项目所有者明确授权；不把哈希计算当作必需功能。见 [TODO](../TODO.md) 和 [测试规范](../.agents/skills/encore/tests/rubric.md)。
