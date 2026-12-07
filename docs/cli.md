# ENCORE v0.4 CLI

在仓库根使用 `python -X utf8 encore.py`，下表省略此前缀。Python 3.11+，无需安装全局命令。通用 `--cases-root DIR`、`--dry-run`、`--verbose`、`--help` 可放在顶层或具体叶命令后。

| 命令 | 作用与必要条件 |
|---|---|
| doctor / platforms | 查看实际原生入口、help 能力与推荐模式；--output 新建本地 JSON |
| skills discover | 复用 v0.3 发现；--sources 自定义配置，--output 新文件 |
| case create --spec FILE --human NAME --statement TEXT | 确认问题/目标及初始侦查授权，创建不可变基础快照；--id 可选，--mock 为无 AI 模拟，--manual-agent Carbon/GPT 强制人工通道 |
| case status ID | 当前已确认状态与任务；--verbose 展示人类档案视图，不能原样交另一 Agent |
| case attest-platform ID --agent Carbon --human NAME --statement TEXT | 声明该人工平台会话实际可用；--unavailable 撤销可用声明 |
| case investigate ID | 准备/执行双独立侦查；--execute 才运行真实原生 CLI；--retry 只重试失败任务 |
| case prosecute ID | 固定目标、准备双向独立检察；新复检轮需 --human/--statement |
| case run ID | 继续未完成批次；--agent Carbon/GPT 可筛选，--retry/--execute 仍需明确；不能越过等待人类节点 |
| case submit ID --task TASK-ID --result FILE --human NAME --statement TEXT | 确认来自对应实际平台的返回包，校验后正式提交冻结 |
| case unseal ID | 仅同轮双方正式提交齐备且平台可用时统一解封 |
| case supplement ID --human NAME --statement TEXT | 人类决定新一轮；--agent 可指定，默认单方调查另由另一方真实复核，完成后等待 |
| case joint ID --human NAME --statement TEXT | 默认 INDEPENDENT_THEN_JOINT；--mode DIRECT_JOINT 明确 B。已有初始研究不重跑；A 无研究时先启动侦查，收齐后再次 joint |
| case waive ID --rule RULE --reason TEXT --scope SCOPE --human NAME --statement TEXT | 记录程序豁免与影响。prosecution scope=case 或 whole prosecution 可省整体检察；assigned-review scope=case 或 supplementary-round:N 可配 --no-peer-review |
| case prepare-trial ID --human NAME --statement TEXT | 未指定则 WAITING_FOR_DRAFTER；--drafter carbon/gpt 才交对应角色正式起草 |
| case trial ID --human NAME --statement TEXT | 人类开始当前卷宗审理，然后等待人类裁决 |
| case question ID --agent Carbon/GPT --human NAME --statement TEXT | 将人类问题交给指定真实角色，不代答 |
| case verdict ID --decision CODE --reason TEXT --human NAME --statement TEXT | 保存实际人类决定；不接受 Agent 充当 human |
| case pause ID --human NAME --statement TEXT | 人类暂缓当前节点，和平台故障暂停分开 |
| case resume ID --human NAME --statement TEXT | 恢复保存节点；不确认的旧任务需 --confirm-stopped TASK-ID，恢复后 run --retry |
| case material ID --agent Carbon/GPT --path RELATIVE | 只读该角色获准材料，未释放则拒绝并记事件 |
| case export ID --output FILE.zip --human NAME --statement TEXT | 导出人类持有完整档案；--agent 指定过滤角色视图；ZIP 必须是新文件且在案件目录外 |
| case archive ID --human NAME --statement TEXT | 采纳/否决/暂缓后人类确认归档，保留摘要、原件和校验 |

真实执行叶命令支持 --timeout 秒（默认 900）。不传 --execute 时仅准备人工任务包，不能把 READY/WAITING_MANUAL 当成功调用。dry-run 只展示计划、不建目录、不探测/调用模型，也不保证运行时前置条件一定满足。

裁决 CODE 支持 ADOPT_CARBON、ADOPT_GPT、ADOPT_JOINT、SUPPLEMENTARY_INVESTIGATION、DEFER、REJECT。保留旧 ADOPT-CARBON、ADOPT-GPT、ADOPT-COMBINED、SUPPLEMENT、SUSPEND 等映射；ASSIGN/JOINT-EXPLORE 记录为发回，后续补充/联合仍由人类明确任务。人类姓名和原话是本地操作声明，不是对人类身份的技术认证。

细节见 [运行器](orchestrator.md)、[案件操作](case-execution.md)、[适配器](platform-adapters.md)。
