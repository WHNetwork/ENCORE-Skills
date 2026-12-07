# 验证范围

当前行为要求与实现对应在 [18 场景](test-cases/scenarios.md)。历史 results/、旧开发报告和 docs/history ZIP 保持原样，不作为当前接口或链接检查范围。删除的旧行为定义由当前场景取代，未把历史推演冒充本次执行。

执行：

```powershell
python -X utf8 -m unittest discover -s tests -v
python -X utf8 -m unittest discover -s .agents/skills/encore/tests -p 'test_*.py' -v
python -X utf8 .agents/skills/encore/tests/check_structure.py
python -X utf8 C:/Users/87323/.codex/skills/.system/skill-creator/scripts/quick_validate.py .agents/skills/encore
git diff --check
```

结构检查使用现有 PyYAML（quick_validate 也使用），不新增运行时依赖。检查当前文档链接、frontmatter、12 状态与实现一致、模板版本、Claim 状态、43 候选及六类能力；不要求形式化组织层级。

[运行器测试](../../../../tests/test_orchestration.py) 使用 Mock；[适配测试](../../../../tests/test_adapters.py) 使用合成 envelope、命令数组和本地 Python 子进程；[状态与重试](../../../../tests/test_state_retry.py) 验证原子提交边界、唯一状态和人工确认；[CLI](../../../../tests/test_cli.py) 跑完整合成项目及错误入口。

本包 31 个原有自动化测试继续覆盖：可配置发现、多来源同名、元数据解析、不执行外部脚本、逐平台可见性/依赖、重扫信任、能力匹配、冲突定位、审查材料间接泄露、调用状态和预期 ID 遗漏检测。只更新术语和契约，不用新实现替代。

真实平台验证须另外记录具体命令、身份、模型、输入与产物，且由用户显式 --execute。本次禁止用真实 AI 代替回归。doctor 只证明本机安装和参数。程序输入过滤未提供 OS 强制读隔离，结构通过不证明科研结论正确。
