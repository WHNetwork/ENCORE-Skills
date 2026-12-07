# 本地工具

仓库入口 `python -X utf8 encore.py --help`，见 [CLI](../docs/cli.md) 和 [能力报告](../docs/platform-capability-report.md)。

专业 Skill 工具保留在 .agents/skills/encore/scripts，随完整包分发：

- discover_skills.py：只读发现。
- generate_registry.py：注册与逐平台确认。
- route_skills.py：匹配和加载建议，不执行。
- validate_skill.py：定位基本检查内容，不自动授予信任。
- skill_invocations.py：新建实际尝试记录、校验和声明预期 ID 遗漏检测。

运行使用标准库，配置为 JSON 语法的 YAML 子集。--output 只新建，不覆盖。见 [发现与注册](../.agents/skills/encore/references/skill-discovery.md) 与 [调用追踪](../.agents/skills/encore/references/skill-invocation.md)。

验证命令见 [测试规范](../.agents/skills/encore/tests/rubric.md)。使用已有 skill-creator，不安装额外依赖。结构检查和合成测试不证明真实模型执行或 OS 隔离。
