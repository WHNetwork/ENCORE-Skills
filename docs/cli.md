# 本地 CLI

`python -X utf8 encore.py [--projects-root projects] project COMMAND`。--projects-root、--dry-run、--verbose 可放全局或具体命令；--dry-run 不写文件、不探测平台，--verbose 显示完整状态。默认简表保留 execute-required 提示。

| 命令 | 参数与用途 |
|---|---|
| doctor / platforms | 位于 project 之外；版本/help 探测，可 --output 新文件 |
| skills discover | 位于 project 之外；可 --sources / --output，复用 v0.3 |
| project create | --spec FILE，--human NAME --statement TEXT；可 --id / --mock |
| project status ID | 当前唯一 project.json |
| project research ID | 初始双方独立研究 |
| project review ID | 双向审查；后续新轮需人类指示 |
| project release-reviews ID | 两份正式报告齐备后统一释放 |
| project follow-up ID | --human / --statement；可重复 --agent Carbon 或 GPT |
| project joint ID | --human / --statement；--mode INDEPENDENT_THEN_JOINT 或 DIRECT_JOINT |
| project prepare-summary ID | --human / --statement；--organizer Carbon 或 GPT，未指定则等待 |
| project human-review ID | --human / --statement；汇总后进入评审 |
| project question ID | --agent Carbon 或 GPT，--human / --statement |
| project decision ID | --decision CODE --reason TEXT，--human / --statement |
| project override ID | --rule --reason --scope，--human / --statement；可补 --independence-impact / --reliability-impact |
| project pause / resume ID | --human / --statement；resume 可重复 --confirm-stopped TASK-ID |
| project material ID | --agent --path；获准原件字节 |
| project archive ID | --human / --statement；终局或暂停后归档 |
| project export ID | --output 新 ZIP，--human / --statement；可 --agent 过滤 |

AI 命令 research、review、run、follow-up、joint、prepare-summary、question 支持 --execute、--timeout（默认 900 秒）。AUTOMATED 不带 --execute 不创建任务或改变完成状态；MOCK 无真实 AI 调用。

`project run ID [--agent Carbon|GPT] [--retry] [--execute]` 只推进当前批次；research/review 同样支持 --retry。retry 表达人类确认重新执行失败/中断任务，保留先前尝试、跳过已提交项。旧任务 RUNNING 先 resume --confirm-stopped；轮末等待人类时不能用 run 自动开新轮。

决定代码：ADOPT_CARBON / ADOPT_GPT / ADOPT_JOINT / FOLLOW_UP / DEFER / REJECT。只有人类评审阶段能最终决定，Agent 名称不能充当 --human。FOLLOW_UP 后另发明确任务，DEFER 暂停。略过整项目交叉审查用 override --rule cross-review --scope project，写实际原因和影响。

错误输出 JSON、退出码 2；键盘中断退出码 130。参数以 --help 为准。示例见 [project-execution](project-execution.md)。
