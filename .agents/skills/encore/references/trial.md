# Trial：庭前准备、人类审理与裁决

## 模块卡

| 项 | 内容 |
|---|---|
| 输入 | 双方全部研究/检察版本、提交解封记录、补充轮次进展、联合报告、证据、Skill 记录、豁免与 case-log |
| 执行职责 | 等待人类指定起草方；编排原始材料与争议；协助人类质证、技术调查及裁决记录 |
| 输出 | court-dossier；空白或人类签署/确认的 verdict；问答、引用核对与异议 |
| 调用条件 | `PRE_TRIAL`、`WAITING_FOR_DRAFTER`、`READY_FOR_TRIAL`、`TRIAL_IN_PROGRESS`、`WAITING_FOR_HUMAN_VERDICT` |
| 与其他模块 | 汇总 Investigation、Prosecution、Evidence、Skill Router；人类发回交 Investigation；有效裁决交 Core |

## 1. 指定起草与引用核对

没有人类指定时进入 `WAITING_FOR_DRAFTER`；可维护已有材料，不能由先完成者起草正式卷宗。
人类指定 Carbon 或 GPT 后保存授权原文、授权人、时间与范围，返回 `PRE_TRIAL`，由被指定的平台角色使用 [court-dossier](../templates/court-dossier.md) 起草。
当前会话不是指定角色时只交接任务和已获准材料，不跨平台冒名完成。

起草方不得修改对方原始侦查/检察报告，删除不利证据、隐瞒豁免、把自己的解释当作对方观点，或把分歧写成共识。
另一方核对自己的原文引用；纠错/异议作为附录原样保留，不能改任何对方原件。尚未反馈写“未反馈”，不是默认同意；核对不构成双方同意才可审理的否决门槛。

## 2. 庭前材料与就绪

1. 案件与程序经过，起草授权、实际隔离及限制、平台暂停与恢复。
2. 双方侦查原版和后续版、双方正式检察报告（含轮次/版本/提交/解封记录）。存在合法豁免或 B 模式未产出的报告时明确列出缺口、原因与豁免链接，不能编造一份补齐。
3. 补充侦查每轮进展、人类轮末选择、联合报告及双方实际贡献。
4. 共识与争议分别列出：双方立场、原文位置、证据、未解决原因、可解决证据。未经双方确认的结论不能列为共识。
5. Claim 总表、完整证据目录（含不利/失败结果），所有引用回到未修改原件与准确版本。
6. 实际 Skill 调用及失败；**全部**程序豁免，逐项披露规则、原因、范围、授权人/时间、独立性和可靠性影响；没有则写“无”。
7. 所有未完成要求、意外接触、引用异议与其他程序缺口。
8. 裁决选项与后果，区分双方非约束性意见；不替人类勾选。

上述齐备后进入 `READY_FOR_TRIAL`，向人类递交确切版本。人类开始审理才进入 `TRIAL_IN_PROGRESS`。

## 3. 人类质证与技术调查

人类可以向任一方提问、要求补证、指定单 Agent 调查、要求共同探索、继续或暂缓审理并裁决。
被问方以本角色回答，区分事实、证据与判断，引用 Claim/证据 ID；答复附到新卷宗版本或问答附录，不改原报告。
指定调查保存 Agent、问题、范围、交回材料；进入 `SUPPLEMENTARY_INVESTIGATION`，默认交另一方复核，豁免则留痕；回庭前仍使用人类指定起草方。
已完成初始侦查/检察的共同探索直接使用现有材料，无需重做。人类改指定起草方时追加授权记录。
质证整理完毕后进入 `WAITING_FOR_HUMAN_VERDICT`；沉默、等待时间或两 AI 同意不能变成裁决。

## 4. 裁决代码

| 代码 | 人类决定 | 后续状态 |
|---|---|---|
| `ADOPT-CARBON` | 采纳 Carbon 方案 | `ADOPTED` |
| `ADOPT-GPT` | 采纳 GPT 方案 | `ADOPTED` |
| `ADOPT-COMBINED` | 综合采纳，写明部分 | `ADOPTED` |
| `SUPPLEMENT` | 补充侦查/补证，写明范围 | `SUPPLEMENTARY_INVESTIGATION` |
| `ASSIGN` | 指定 Agent 与调查任务 | `SUPPLEMENTARY_INVESTIGATION` |
| `JOINT-EXPLORE` | 双方共同探索，记录 A/B 与范围 | `SUPPLEMENTARY_INVESTIGATION` |
| `SUSPEND` | 人类暂缓，记录恢复条件 | `DEFERRED` |
| `REJECT` | 否决当前方向 | `REJECTED` |

人类暂缓与 `SUSPENDED_PLATFORM_UNAVAILABLE` 不同，后者由平台故障触发，恢复不撤销人类暂缓。

## 5. 裁决记录与归档

使用 [verdict](../templates/verdict.md)。Agent 只预填文档信息和审理材料，裁决、理由、后续指示、签署保持空白。
人类在对话中已给出裁决，可原文转录并注明时间、来源、转录者，按模板记录人类确认；未经确认不生效，不能由 Agent 推断理由或签名。
有效人类裁决后 Core 追加状态变化；采纳不会自动把 Claim 升为 Tested/Reproduced，否决也不自动使其 Contradicted。
采纳/否决/暂缓后，由人类决定归档；保留全部历史、原件、异议、豁免、暂停恢复与裁决。
