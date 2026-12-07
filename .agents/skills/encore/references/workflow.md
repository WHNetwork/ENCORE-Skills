# 研究工作流

## Independent Research

输入：研究简报、双方相同的获准基线、本方可用专业能力。双方分别提出新方案、替代路线，检查理论、实现、实验和证据。输出 [independent-research-report](../templates/independent-research-report.md)，列来源、假设、实际运行、失败结果、Claim 状态和后续验证。双方正式提交前不交流实质成果。

## Cross Review

双方各自审查对方已释放的研究，明确目标报告与版本，覆盖理论、技术、实验、证据和创新性。使用 [cross-review-report](../templates/cross-review-report.md)，每条问题写依据、影响与可行验证；保留可发展的新思路，不泛化否定。

本轮审查报告及任何间接产物保持隔离，双方都提交后才能统一释放。单方提交不能提前交换意见。已释放的前轮意见可用于后轮。

## Follow-up Research

人类指定问题及实际执行者（一方或双方）。每轮 [follow-up-research-report](../templates/follow-up-research-report.md) 写新增证据、方案修改、已解决、未解决和下一轮计划；实现的 progress 五字段分别是 new_evidence、plan_changes、resolved、unresolved、next_plan。无固定上限，每轮完成进入等待人类决定，不自动迭代。

## Joint Exploration

A：先独立再联合，复用已完成研究，不重跑初始报告。仓库 joint 在 CREATED 时先完成独立研究，之后再次 joint 才开始联合批次。
B：明确 DIRECT_JOINT，记录省略独立预研的程序例外。

双方实际贡献依次提交；后一方拿前一方已提交的联合贡献。使用 [joint-exploration-report](../templates/joint-exploration-report.md)，标 JOINT_EXPLORATION、各自贡献、共识和剩余分歧。第一方缺席或失败不允许第二方冒充双方完成。轮末仍等待人类，直接联合不自动免交叉审查。

## Research Synthesis 与 Human Review

完成审查或明确整项目例外后，人类指定 organizer。使用 [research-synthesis-report](../templates/research-synthesis-report.md) 汇总双方方案、Claim 与证据、实际 Skill 调用、全部原始报告位置、反证、分歧、程序例外、模型和隔离限制。整理不是改写双方原件，也不构造共识。

汇总完成才进入人类评审。人类可向任一方提问，答案用补充报告保留；未完成问题可 retry，不能自动采纳。
人类在 [human-decision-record](../templates/human-decision-record.md) 选择 ADOPT_CARBON、ADOPT_GPT、ADOPT_JOINT、FOLLOW_UP、DEFER 或 REJECT，并写理由、范围和后续任务。FOLLOW_UP 后需要新的明确任务指示；DEFER 暂停并保留恢复节点。
