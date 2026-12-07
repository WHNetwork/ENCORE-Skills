# 专业 Skill 调用与结果追踪

调用属于当前平台上的真实 Agent 动作。`route_skills.py` 只准备交接，`skill_invocations.py` 只记录/检查；二者都不调用模型、启动 CLI 或运行外部 Skill 脚本。

## 1. 调用前

1. 按 [skill-discovery](skill-discovery.md) 确认真实安装与本会话可见性。
2. 按 [skill-governance](skill-governance.md) 读取所选 SKILL.md，审查直接依赖、按需引用与拟执行脚本；核实当前平台工具、权限、网络/数据传输授权。只读取本项目获准输入。
3. 依 [skill-routing](skill-routing.md) 保存路由报告。需要激活、缺失、不兼容、审查未完成或依赖/权限不满足时如实记录原因；可选择已准备好的替代 Skill，或记录“未调用外部 Skill”后使用自身能力。
4. 在真实平台加载：Codex CLI/IDE 使用 `$实际名称` 或明确请求；Antigravity App/CLI 使用 `/实际名称` 或明确请求，独立 IDE 先看实际菜单。渐进读取资源，平台差异见 [platform-compatibility](platform-compatibility.md)。不把一个界面的语法当作所有界面的 API。决定后执行须有实际决定与后续任务授权；PAUSED 暂缓未恢复时不继续实质研究。

## 2. 结果状态

| 状态 | success | 说明 |
|---|---|---|
| SUCCEEDED_UNVERIFIED | true | 平台实际完成任务，有输出；科研有效性另记 |
| FAILED | false | 实际尝试失败，记录权限/依赖/工具错误等原始原因 |
| NEEDS_ACTIVATION | false | 已发现但本平台尚未确认加载/启用 |
| NOT_FOUND | false | 所需 Skill 不存在或只有外部候选 |
| INCOMPATIBLE | false | 当前平台不支持所需工具或机制 |
| CONFLICT | false | 与协作规则或授权冲突，停止相关操作并留具体冲突 |
| SKIPPED | false | 有理由决定不调用，含自身能力替代 |

v0.2 记录的 invoked/not-found/failed/skipped/conflict 原件保留；其 invoked 不自动证明成功或科研有效。新记录采用本表，不回写历史。

## 3. 完整记录

使用 [skill-invocation-record](../templates/skill-invocation-record.md)，每次尝试独立编号 `SK-CB-001` / `SK-GP-001`，包括时间（含时区）、项目、阶段、目的、输入、来源、真实加载方式、输出/路径、success、失败原因、后续 Evidence 状态；可获取版本、模型、运行标识追加登记。双方使用同一方法时仍各自留记录和目的，不能共同复用一次执行冒充两次独立调用。

模板中的 JSON 字段可交给脚本新建一份机器记录：

```powershell
python -X utf8 .agents/skills/encore/scripts/skill_invocations.py record --input attempt.draft.json --output SK-GP-001.v1.json
python -X utf8 .agents/skills/encore/scripts/skill_invocations.py validate --index invocation-index.json
```

私有索引格式：`{"expected_invocation_ids":["SK-GP-001"],"record_files":["SK-GP-001.v1.json"]}`；路径相对索引文件。验证器检查必填、状态、时区、重复 ID，并对照任务报告/产物中实际提及的预期 ID 找出整条遗漏。单独一份日志不能发现从未声明的调用；操作者须把所有实际尝试纳入预期清单。修订记录另存新版本；索引选择同一尝试的当前版本，历史文件保留。

## 4. Evidence 接口

完成状态与验证状态分开：新成功输出必须 `PENDING`。人工或实际 Evidence 审查后可记 SUPPORTED、CONTRADICTED、UNRESOLVED，并提供 reviewer、reviewed_at、method、evidence_ids、reference、scope。未调用可记 NOT_APPLICABLE。

公式、引文、代码都先作为待审查材料；不得自动变更任何 Claim。调用记录验证只核对结构与审查记录是否齐全，不能判定数学正确、论文支持关系或实验真实性。实际审查依据 [Evidence](evidence.md)，错误公式可能在限定条件下有反驳证据，缺数据仍不等于被证伪。

## 5. 隔离与移交

调用输入、路由报告、日志、缓存、图表、共享 Skill 的临时产物都留本方获准目录。交叉审查同轮双方正式提交冻结并统一释放前，不把另一方交叉审查内容或间接产物交给 Skill。释放后按许可逐项移交；共享索引只记无实质内容的提交元数据。文书/脚本不提供文件系统权限隔离。
