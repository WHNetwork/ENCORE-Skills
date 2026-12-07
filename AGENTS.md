# AGENTS.md — ENCORE v0.4.1 仓库开发规则

本文件约束开发 ENCORE 本身；研究项目运行规则见 [.agents/skills/encore/SKILL.md](.agents/skills/encore/SKILL.md)。

## 产品边界

- ENCORE 是通用双 Agent 科研协作 Skill。Carbon 固定使用 Google Antigravity CLI，GPT 固定使用 OpenAI Codex CLI；双方平等创新和审查，不新增研究 Agent。
- 默认独立研究、双向交叉审查、同轮双方提交冻结后统一释放。补充研究无固定轮数，轮末由人类决定。
- 支持先独立后联合、人类明确直接联合；联合成果标 JOINT_EXPLORATION 与真实贡献，不冒充独立来源。
- 人类指定汇总整理方并作最终决定。程序例外记录规则、原因、范围、授权人/时间及独立性、可靠性影响。
- 保留 Claim 状态 Hypothesis、Plausible、Implemented、Tested、Reproduced、Contradicted、Unresolved。缺数据不等于被证伪。
- 不造假、冒名、改已提交原件、隐瞒实质反证或代作人类决定。程序隔离不等于 OS 强制读隔离。

## 实现约定

用户已授权 v0.4.1 精简重构及仓库 CLI、原生双平台调用、原子 JSON、简单文件锁和版本化报告。仅 AUTOMATED / MOCK，真实 AI 调用须 --execute；未确认不创建执行任务或完成结果。开发验证只用 Mock、本地合成进程和版本/help 探测。

project.json 是唯一状态，events.jsonl 只供审计，不重建状态。任务/批次表达运行中、失败、半提交；顶层只保留主要科研阶段。人类确认后重试未完成任务，已提交任务不重复。不要增加重复状态副本或文件内容校验机制。

保留 v0.3 专业 Skill 发现、注册、路由、基本检查、调用追踪的现有实现。外部候选与本机注册分开，逐平台 availability；扫描不授予信任或自动安装。

SKILL.md 简洁，保留触发条件、身份、核心规则和按需引用；细节放 references，使用 templates。frontmatter 使用标准字段，description <=1024 字符且不含尖括号。配置为 JSON 语法的 YAML 子集，无新增运行依赖。

## 操作边界

未经用户明确要求，不 push、创建远程分支或发布，不安装全局 Skills、修改全局配置或仓库外科研项目，不改历史快照 ZIP 或既有研究数据。当前源码、规范、模板和测试可按授权重构。不得 reset、clean、stash 或覆盖用户未提交修改。

## 验证

修改 Skill 后运行 skill-creator 的 quick_validate.py（存在时）、相对链接与 [.agents/skills/encore/tests/rubric.md](.agents/skills/encore/tests/rubric.md) 一致性检查，并运行：

```powershell
python -X utf8 .agents/skills/encore/tests/check_structure.py
python -X utf8 -m unittest discover -s .agents/skills/encore/tests -p 'test_*.py' -v
python -X utf8 -m unittest discover -s tests -v
git diff --check
```

状态修改同步实现、架构、模板和行为测试。结构检查不能替代行为测试，Mock 不能证明真实平台认证、加载和执行。调用记录检测仅能对照已声明预期 ID，不宣称能发现完全未声明的执行。历史执行报告不回写。
