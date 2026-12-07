# ENCORE 裁决书（Verdict）

> **本文件的裁决、理由与签署栏只能由人类填写。**
> Agent 可以填写“文档信息”与“审理材料”，其余栏目必须保持空白；
> 如转录人类口头裁决，须在“转录说明”中注明，并经人类确认后才生效。

## 文档信息

| 字段 | 值 |
|---|---|
| 文档类型 | verdict |
| 模板版本 | 0.4 |
| ENCORE 版本 | 0.4.0 |
| 案件编号 | ENC-YYYYMMDD-slug |
| 案件状态（裁决前） | TRIAL_IN_PROGRESS / WAITING_FOR_HUMAN_VERDICT |
| 文档版本 | v1 |
| 审理依据 | trial/court-dossier.vN.md（版本） |

## 1. 审理材料

（Agent 可填写：本次审理所依据的文件清单与版本。）

## 2. 裁决（人类填写）

- [ ] ADOPT-CARBON 采纳 Carbon 方案
- [ ] ADOPT-GPT 采纳 GPT 方案
- [ ] ADOPT-COMBINED 综合采纳（写明采纳哪些部分）：
- [ ] SUPPLEMENT 要求补充侦查 / 补充证据：
- [ ] ASSIGN 指定调查（Agent 与任务）：
- [ ] JOINT-EXPLORE 要求双方共同探索（范围与 A/B 模式，沿用已有独立材料）：
- [ ] SUSPEND 暂缓（恢复条件）：
- [ ] REJECT 否决当前方向

## 3. 裁决理由（人类填写）

## 4. 对后续工作的指示（人类填写）

## 5. 签署（人类填写）

| 裁决人 | 日期 |
|---|---|
| | |

## 6. 转录说明（仅在 Agent 转录时填写）

- 转录者：
- 人类指示时间与原文：
- 人类确认：未确认 / 已确认（日期）

## 7. 生效后的状态记录（仅依据有效人类裁决）

| 人类裁决来源与确认 | 代码 | 目标状态 | 采纳/调查范围或恢复条件 | case-log 记录 |
|---|---|---|---|---|

ADOPT-CARBON / ADOPT-GPT / ADOPT-COMBINED → ADOPTED；SUPPLEMENT / ASSIGN / JOINT-EXPLORE → SUPPLEMENTARY_INVESTIGATION；SUSPEND → DEFERRED；REJECT → REJECTED。
未有人类有效裁决时本表不填写，不能因共识或等待超时自动采纳；裁决不自动改变 Claim 证据状态。
