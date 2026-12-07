# ENCORE 专业 Skill 调用记录

## 文档信息

| 字段 | 值 |
|---|---|
| 文档类型 | skill-invocation-record |
| 模板版本 | 0.4.1 |
| ENCORE 版本 | 0.4.1 |
| 记录 ID/项目编号 | SK-CB-001 或 SK-GP-001 / 实际项目 |
| Agent/平台 | Carbon=Antigravity；GPT=Codex |
| 时间/阶段/轮次 | ISO 8601 含时区 / 当前阶段 / 实际轮次 |
| 文档版本/前版 | v1 / 无或旧记录路径 |
| 路由报告/授权 | 路径与版本 / 人类任务或合法交接记录 |

## 实际尝试

- Skill 名称、可获取版本、注册 ID：
- 来源/本地 SKILL.md 路径/发现方法：
- 调用目的与输入内容或获准文件/版本：
- 实际平台加载/调用方式与运行标识（不可获取如实说明）：
- 输出内容或结果文件位置：
- 状态/是否成功/失败原因（无失败写不适用）：
- 基本审查、依赖与权限依据：
- 后续验证状态/证据 ID/审查范围与依据：

## 冲突（无则写无）

| 外部文件/章节与动作 | 科研协作/阶段规则或授权冲突 | 已停止/调整操作 | 替代方案/处理依据 |
|---|---|---|---|

## 配套 JSON 记录示例（按真实情况填写）

```json
{
  "id": "SK-GP-001",
  "skill_name": "实际名称",
  "agent": "GPT",
  "platform": "codex",
  "invoked_at": "2026-12-07T12:00:00+08:00",
  "project_id": "实际项目编号",
  "stage": "Independent Research",
  "purpose": "实际目的",
  "inputs": ["实际输入内容或获准路径/版本"],
  "outputs": ["实际输出内容或路径"],
  "status": "SUCCEEDED_UNVERIFIED",
  "success": true,
  "verification_status": "PENDING",
  "source": "实际 SKILL.md 路径/来源",
  "invocation_method": "实际平台加载和执行操作",
  "authorization_reference": "实际授权/交接记录",
  "failure_reason": "不适用"
}
```

示例不证明发生过调用。失败状态须 success=false 并写实际 failure_reason。Evidence 已审后另增记录版本，附 `evidence_review`：reviewer、reviewed_at、method、evidence_ids、reference、scope；不能仅因调用成功标为已验证。未释放前日志及所有产物留本方目录。
