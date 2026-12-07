# 项目状态与数据

ENCORE 由两个平等的研究 Agent 协作。运行器只执行确定性程序，不承担研究身份或人类决定。行为规则见 [workflow](workflow.md) 和 [governance](governance.md)。

## 状态

| 状态 | 含义与允许操作 |
|---|---|
| `CREATED` | 研究简报和基线已保存，可开始独立研究或人类指定直接联合 |
| `INDEPENDENT_RESEARCH` | 双方独立研究；完成情况在 batch 中；双方完成才释放初始报告 |
| `CROSS_REVIEW` | 双方独立审查；半提交不释放，齐备后显式 release-reviews |
| `FOLLOW_UP_RESEARCH` | 按人类指定的一方或双方补充，完成后等待人类 |
| `JOINT_EXPLORATION` | 双方实际贡献依次提交，完成后等待人类 |
| `WAITING_FOR_HUMAN_DECISION` | 人类选择补充、共同探索、交叉审查或汇总 |
| `RESEARCH_SYNTHESIS` | 等待人类指定整理方或该方提交研究汇总 |
| `HUMAN_REVIEW` | 人类阅读汇总、指定提问并决定 |
| `PAUSED` | 平台不可用、执行失败或人类暂缓；只整理已有材料 |
| `ADOPTED` | 人类明确采纳，可归档 |
| `REJECTED` | 人类明确拒绝，可归档 |
| `ARCHIVED` | 终态，可只读查看和导出 |

合法主要路径：
CREATED → INDEPENDENT_RESEARCH → CROSS_REVIEW → RESEARCH_SYNTHESIS → HUMAN_REVIEW → ADOPTED / REJECTED → ARCHIVED。
补充与联合完成转 WAITING_FOR_HUMAN_DECISION，再由人类选择下一步。
任何非终态可因平台或人类指示暂停，恢复保存节点。直接联合可从 CREATED 开始，记录省略独立预研的程序例外；汇总前仍需要交叉审查或人类明确的整项目审查例外。

task 状态：PLANNED、RUNNING、SUBMITTED，以及 FAILED / TIMED_OUT / INTERRUPTED 等失败结果。batch 状态：PLANNED、RUNNING、PARTIALLY_SUBMITTED、SUBMITTED、RELEASED、COMPLETED。半提交不新增项目状态。

## 权威数据

`projects/PROJECT-ID/project.json` 是唯一当前状态，包含任务、批次、报告版本索引、证据记录、人类指示、例外及决定。`events.jsonl` 是操作审计日志，不能重建或覆盖状态。

报告原件在各方 research / review / follow-up / joint / synthesis 子目录；每次尝试使用新目录。workspace 保存获准输入副本、任务、schema、prompt 与真实进程日志。人类简报放 shared，决定和例外放 output。没有重复证据注册表；Claim 与科研证据详情保留在原始报告，项目 evidence 只登记接收产物及待核实状态。

JSON 原子替换和项目 OS 文件锁防止并发写入。损坏的 project.json 报错，由人类处理；不从日志推测恢复。旧版本数据不自动迁移。

## 输入边界

独立任务只拿基线。交叉审查拿已释放研究，不拿同轮任何审查内容。后续任务拿本方或已释放报告、产物与明确联合贡献。角色导出同样过滤，完整 ZIP 只供人类持有；两个 Agent 不读取父项目状态。

本地文件系统没有两角色强制读隔离。输入过滤、授权说明、角色访问接口都应遵守，不能声称它们替代 OS 权限。
