# v0.4 Orchestrator 运行规则

适用于仓库内 `python encore.py ...`。实现位于 `src/encore/`，不是第三个 Agent；只复制本 Skill 的其他科研项目不会自动获得运行器。原手工 relay 接口继续有效，既有案件不自动迁移。

## 执行通道

- `doctor` / `platforms` 只探测本机路径、版本与 help。Codex 使用真实 `exec`、工作目录、stdin、结构化输出；Antigravity 只识别通过本地 help 检查的原生 `agy`，不把桌面应用/编辑器/语言服务器算作 Agent CLI。
- 两边可靠原生 CLI 可用时为 AUTOMATED；缺 CLI 时为 HYBRID，生成任务包交对应真实平台。人工通道必须由人类声明该平台实际可用，不能通过导出文件伪造可用性。平台确实不可用仍进入 SUSPENDED_PLATFORM_UNAVAILABLE。
- `--execute` 明确确认本次待执行真实调用；没有它仅准备任务包。Mock 模式仅生成明确标为合成数据的报告，不调用模型、不证明真实平台行为。

## 程序检查

1. 创建时人类确认问题/目标/范围、基础材料、资源与限制、科研深度（STANDARD / DEEP / OPEN_RESEARCH）。同一冻结任务书与基础快照给两方。
2. 独立侦查分开工作目录与上下文，顺序执行也不向第二方复制第一方产出。报告正式收回后原版冻结；已提交任务不重跑。
3. 双向检察只分发已释放研究及证据。首份提交为 PROSECUTION_PARTIALLY_SUBMITTED，双方齐备为 PROSECUTION_SUBMITTED；unseal 再统一释放，不回写原件。新轮重新隔离。
4. 补充每轮实际返回新增证据、方案变化、已解决、未解决、下一步五项进展。完成转 WAITING_FOR_HUMAN_DECISION，不自动新开轮。指定单方调查默认由另一方实际复核；省略复核须有范围匹配的 WR。
5. 共同探索 A 沿用已有独立成果，无成果时先独立；B 人类明确指示直接联合，自动记录省略预研的 WR。第二方收到第一方实际贡献后执行，联合索引标 JOINT_EXPLORATION，不推定共识。
6. 庭前缺指定则 WAITING_FOR_DRAFTER。只有指定者的平台起草；运行器附全部原件目录、证据、运行信息、豁免和未解决分歧声明，不代写科学结论。
7. trial 由人类开启，随后等待人类裁决；question 发给实际角色。verdict 只接受人类操作声明和原话/理由，Agent 结果不能触发采纳。CLI 声明是合作操作记录，不是密码学身份认证。

## v0.3 集成

直接调用原有发现/注册/route/调用记录校验函数，不另建技能协议。每个角色可提供自己的注册表；未提供时使用候选表，绝不当作已安装。能力标签来自本案任务分析，选中 Skill 要有实际尝试或明确 skipped 记录。产物/调用记录连同原始报告冻结，科研有效性仍待 Evidence 审查。

## 隔离与恢复

任务包只含清单材料、同版 ENCORE 与模板；完整档案、检查点和对方封存材料不交给 Agent。`material` 和按角色 export 拒绝未释放内容并记事件。工作目录、内容过滤、SHA-256 都不是 OS 读访问控制，标为 **PROCEDURAL**；CLI 的沙箱参数也未实测为两角色之间的强隔离。

事件日志记录提交与状态检查点。检查点先落盘，完整 journal 行为提交点，case.json 是原子更新的状态视图。意外中断可重建最新已提交视图；冻结报告不重写。无法确认的旧运行任务须人类确认进程已停止，不按可能复用的旧 PID 杀进程或盲目重复调用。超时/用户中断按进程树终止并保存输出；恢复从具体未完成节点继续。

CLI 细节与限制见仓库 docs/cli.md、docs/orchestrator.md、docs/platform-adapters.md、docs/case-execution.md。不得将结构/Mock 测试结果冒充真实双平台运行。
