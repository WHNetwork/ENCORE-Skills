# 专业能力选择

保留现有 Discovery、Registry、Routing、Validation、Invocation 工具，不复制专业方法。Carbon 与 GPT 都按当前任务选择能力；不按角色永久分配创新或严谨性。

1. [发现与注册](skill-discovery.md)：逐平台确认磁盘元数据、当前会话可见性和来源。
2. [基本检查](skill-governance.md)：检查拟用指令、引用、脚本、依赖、权限与具体冲突。
3. route_skills.py 按能力、领域、任务文本给候选和明确理由，READY 优先；没有可用项时报告原因，可明确记录未调用外部 Skill 后使用自身能力。
4. [实际调用与追踪](skill-invocation.md)：本平台真实加载，记录成功、失败或跳过；产物进入待审查证据，执行成功不等于科研有效。

六类能力及外部候选标签见 config/skill-categories.yaml 和 config/skill-registry.yaml。领域和能力由任务决定，不绑定固定题目；扫描不授予 AVAILABLE 或 TRUSTED，注册不安装。

请求示例（合成，实际使用需填真实授权和路径）：

```json
{
  "project_id": "PROJECT-example",
  "task": "核查数学机制",
  "problem": "推导适用条件是什么？",
  "purpose": "提出和验证新机制",
  "expected_output": "带前提、反例和未知的推导",
  "agent": "GPT",
  "platform": "codex",
  "stage": "Independent Research",
  "project_state": "INDEPENDENT_RESEARCH",
  "capabilities": ["Mathematical Reasoning"],
  "research_domains": ["mathematics"],
  "platforms_available": true,
  "permissions_confirmed": true,
  "authorization_reference": "实际人类任务记录",
  "authorized_inputs": [],
  "inputs": []
}
```

使用 `python -X utf8 .agents/skills/encore/scripts/route_skills.py --registry registry.local.json --request task.json --output routing.v1.json`，输出 [skill-routing-report](../templates/skill-routing-report.md) 所需信息，仍未执行。

输入逐项有 path、owner（Carbon/GPT/human/public/joint）、kind、origin_stage，路径在 authorized_inputs 内。对方/联合材料需 release.reference 或完整 procedure_exception（规则、原因、范围、授权人/时间、独立性和可靠性影响及引用）。Cross Review 来源的摘要、Claim、Skill 产物也需来源 round、该轮双方冻结提交元数据和统一释放记录，不混轮次；已释放的前轮可用于后轮。

Cross Review 请求填当前 round；Human Review 填 human_task_reference；Post-Decision 同时填 human_decision_reference 和 human_task_reference。PAUSED 时不继续实质研究。脚本检查声明的上下文，不能证明外部授权真实性或 OS 隔离。

每次实际尝试使用 [skill-invocation-record](../templates/skill-invocation-record.md)，双方各自记录目的、输入、加载方式与产物。平台机制见 [platform-compatibility](platform-compatibility.md)。未释放的路由报告、日志、缓存和产物仍留本方，不因共同方法而交换同轮审查意见。
