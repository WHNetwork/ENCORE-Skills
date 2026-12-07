# ENCORE v0.4.1

ENCORE 是通用双 Agent 科研协作与交叉验证 Skill。Carbon 使用 Google Antigravity CLI，GPT 使用 OpenAI Codex CLI。双方平等创新与验证，人类指定研究汇总整理方并作最终决定。

流程：独立研究 → 双向交叉审查 → 人类选择补充研究、联合探索或汇总 → 人类评审与决定。双方提交前保持研究独立；同轮两份审查都提交后才统一释放。补充研究不设固定轮数，联合成果注明实际贡献与共同来源。

Skill 在 [.agents/skills/encore/SKILL.md](.agents/skills/encore/SKILL.md)。仓库另提供 Python 标准库运行器，专业 Skill 发现、注册、路由、审查和调用记录沿用 v0.3。复制 Skill 包不会安装运行器或专业 Skills。

```powershell
python -X utf8 encore.py doctor
python -X utf8 encore.py project create --spec research.json --id PROJECT-demo --mock --human "研究者" --statement "运行合成演示"
python -X utf8 encore.py project research PROJECT-demo
python -X utf8 encore.py project review PROJECT-demo
python -X utf8 encore.py project release-reviews PROJECT-demo
```

research.json 最少含 `{"question":"研究问题","goal":"预期目标"}`。MOCK 仅生成合成结果；真实项目创建时省略 --mock，执行研究任务时显式 --execute。缺少确认只提示，不启动任务。任一平台不可用即暂停。doctor 只探测安装和参数，不证明认证或模型调用成功。

使用说明：[上手](docs/getting-started.md)、[CLI](docs/cli.md)、[执行示例](docs/project-execution.md)、[运行器与恢复](docs/orchestrator.md)、[适配器](docs/platform-adapters.md)、[本机能力](docs/platform-capability-report.md)、[架构](docs/architecture.md)、[专业 Skill 生态](docs/skill-ecosystem.md)。

project.json 是唯一状态，events.jsonl 只审计；报告提交后保留版本。材料过滤未提供 OS 强制读隔离。旧项目数据不自动迁移，历史开发报告与 docs/history ZIP 保留原样，其描述不作为当前接口。

验证见 [测试规范](.agents/skills/encore/tests/rubric.md)，开发规则见 [AGENTS.md](AGENTS.md)，限制见 [TODO.md](TODO.md)。
