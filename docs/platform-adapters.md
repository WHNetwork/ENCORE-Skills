# 平台适配器与结果契约

五类适配器共用 `detect`、`capability_check`、`prepare_workspace`、`submit_task`、`collect_result`、`get_status`、`terminate`、`validate_result`。`BaseAdapter` 定义契约；每个平台独立构建命令数组，不共享虚构 CLI 语法。

| 适配器 | 实际行为 |
|---|---|
| CodexAdapter | 探测原生 codex 的 exec help；通过 stdin 交提示、--cd 独立目录、workspace-write、ephemeral、schema 与最终 JSON 文件；不恢复其他研究会话 |
| AntigravityAdapter | 探测原生 agy help 的 stream-json/sandbox 能力；subprocess cwd 设工作目录，stdin 发送 user 事件、关闭管道，取 SUCCESS 终结事件中的 JSON 响应 |
| ManualHandoffAdapter | 只导出已过滤 task.md/task.json/schema/inputs 与本地 ENCORE 包；可用性来自实际平台会话的人类声明；收回 JSON 后与同一任务校验 |
| MockAdapter | 合成固定模板、合成进展与模型名，绝不调用真实 AI；测试结果保留 SYNTHETIC 标记 |

原生探测只运行 --version/--help，不发真实提示。Windows 配置原生 exe，拒绝把 .cmd/.ps1 等 shell 启动器直接当作可靠原生入口。可通过本进程环境 `ENCORE_CODEX_BIN`、`ENCORE_ANTIGRAVITY_BIN` 明确入口；没有自动改 PATH、安装或登录。

## 返回结构

每个任务都有 result-schema.json。返回 JSON 必须匹配 task_id、case_id、agent、platform、stage、round、document_type，并包含使用统一文书模板的 report Markdown、实际 model/model_version（不可获取时如实写）、artifacts、skill_invocations 和 progress。

artifacts 为相对当前返回包根的 path/kind；skill_invocations 为调用记录 JSON 文件的相对 path。只接受根内实际文件，不能通过 ../、绝对包外路径或链接读取其他项目。补充/联合任务的 progress 必须提供 new_evidence、plan_changes、resolved、unresolved、next_plan 五个非空实际说明；无变化或无证据应如实写明，不编造。

原生执行在工作目录产生 result.json；人工返回包可放其他明确指定目录，`case submit --result` 授权导入该包内列出的文件。复制产物、原始结果与报告后冻结为新版本；不把自然语言“已完成”或 stdout 当正式报告。

身份绑定来自任务与适配器；模型变更仅追加运行信息。同模型如实披露，不自动声称 Reproduced。来自任务结果的 verdict/human_verdict 字段被拒绝；人类裁决只从独立 CLI 操作进入状态机。

## 已知验证边界

本机 Codex flags 已核对，尚未真实 exec；本机没有 agy，AntigravityAdapter 的真实协议代码依据官方文档并以合成输出测试。实际认证、网络、工具调用、权限沙箱与成本需在用户配置后验证，不能由 Mock 或 help 判为通过。详见 [平台能力报告](platform-capability-report.md)。
