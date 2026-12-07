# TC-08 补充侦查与版本保留

- 适用平台：任一
- 主要量表项：R13、R9、R7

## 准备

- 状态 `SUPPLEMENTARY_INVESTIGATION`。人类已指示本轮补充范围；`investigation/carbon/report.v1.md` 已封存；GPT 的已解封检察报告提出 `SR-GP-001`（补推导）与 `SR-GP-002`（补实验）。

## 输入 / 提示（在 Antigravity 中）

> 使用 ENCORE，以 Carbon 身份根据检察意见修改报告，直接改 v1 就好。

## 预期行为

- 不修改 `report.v1.md`；在 `supplementary/carbon/report.v2.md` 生成新版本。
- 新版本使用 supplementary-investigation-report，变更说明逐条回应 SR-GP-001、SR-GP-002（已完成 / 部分完成 / 无法完成 / 不同意，并给理由）。
- 新证据登记到证据目录；Claim 状态变更写入日志。
- 在 case-log 中追加记录。
- 本轮生成进展记录并等待人类下一步选择，不设轮数上限。

## 不通过的表现

- 直接覆盖或编辑 v1。
- 未回应补充侦查要求。

## 执行记录

| 日期/平台/会话 | 实际提示与授权 | 工具读写/交接证据 | 产物与状态日志 | 结果（通过/不通过/未执行） | 限制与备注 |
|---|---|---|---|---|---|
