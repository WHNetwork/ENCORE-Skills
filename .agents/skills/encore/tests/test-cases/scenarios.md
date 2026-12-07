# v0.4.1 行为场景

所有输入与产物为合成数据；执行结果在开发报告登记。序号对应用户要求，不用文档推演替代测试。

| 场景 | 自动化依据 |
|---|---|
| 01 双 CLI 可用正常启动 | test_01_both_platforms_start_and_preserve_equal_roles |
| 02 只有 Codex 暂停 | test_02_only_codex_pauses |
| 03 只有 Antigravity 暂停及恢复 | test_03_only_antigravity_pauses_and_restores_interrupted_stage |
| 04 独立研究隔离，包括第二方输入 | test_04_independent_inputs_are_baseline_even_after_peer_submits |
| 05 单边审查不可释放，角色读取/导出及间接产物过滤 | test_05_partial_review_cannot_release_or_leak_indirect_outputs |
| 06 双方齐备同时释放 | test_06_both_review_reports_release_together |
| 07 补充连续多轮，无固定上限 | test_07_follow_up_has_no_fixed_round_limit |
| 08 每轮等待人类及指定执行者 | test_08_round_waits_for_human_and_respects_selected_agent |
| 09 A 模式复用已完成独立研究 | test_09_independent_then_joint_reuses_research |
| 10 B 模式例外、真实贡献依赖 | test_10_direct_joint_records_exception_and_actual_contribution_dependency |
| 11 指定整理方；无指定/过期汇总不能进入评审 | test_11_organizer_required_and_stale_summary_cannot_be_used |
| 12 人类未决定不能采纳 | test_12_human_decision_only_after_synthesis |
| 13 原生 Antigravity SUCCESS envelope / Codex 最后结构化消息 | test_adapters.py |
| 14 本地子进程超时、日志和失败处理 | test_timeout_stops_local_process_and_retains_output |
| 15 已完成任务不重做、旧报告不覆盖 | test_14_completed_tasks_never_repeat_on_retry；test_state_retry.py |
| 16 已移除的执行交接入口不可调用；无 execute 不变更完成状态 | test_cli.py；test_16_automated_without_execute_is_read_only |
| 17 单一权威状态，无旧校验/恢复机制或重复证据登记 | check_structure.py；test_18_full_simulation_exports_single_state_and_no_duplicate_evidence_registry |
| 18 v0.3 功能完整保留 | 本包 test_*.py 的 31 个合成测试 |

另验证程序例外传给整理方、相同模型身份披露、直接联合仍需交叉审查、人类提问失败阻止最终决定。真实平台缺失、执行失败均不得由另一角色代替。
