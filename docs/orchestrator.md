# 运行、提交与恢复

运行器接收人类 spec 与指示，将阶段规划为批次和角色任务。实际执行前检查双平台；不可用即保存中断节点并 PAUSED，不替代另一方。

每次尝试使用新 workspace，复制获准基线/本方/已释放材料及完整 Skill，保存任务、schema、prompt、路由报告。汇总/问答另附例外、证据索引、人类指示与元数据。输入字段定位 workspace 内材料。程序隔离依赖各方遵守范围，没有 OS 强制读隔离。

接收报告先验证身份、阶段、模板、产物存在和 Skill 记录，再新建不可覆盖的 submission-NNN/report.v1.md 与产物。任务 SUBMITTED、报告和证据索引在一次 project.json 原子替换中提交。新轮/重试使用新目录，汇总直接引用指定整理方原始报告，不重复存正文。

project.json 是唯一状态，events.jsonl 审计重要操作和人类指示，不重建状态。OS 文件锁覆盖同项目操作；进程退出后锁释放。超时终止进程树并保留 stdout/stderr，无重复证据注册表或自动重建流程。

1. status 查看最后保存的任务。
2. 保存为 RUNNING 的任务，确认实际进程已停止后 resume --confirm-stopped TASK-ID --human NAME --statement TEXT；不自动杀死存储的旧 PID。
3. 原生失败修复平台后 resume，再 run --retry（原生另加 --execute）。只执行未完成项，保留每次尝试，已提交不重做。
4. project.json 损坏明确报错。文件写出但未提交的中断产物保留，新尝试不覆盖。

完整导出供人类持有；--agent 过滤可见材料，排除项目状态和未释放对方内容。日志和原始版本的科学真实性仍需审查。结果契约见 [Skill 运行器参考](../.agents/skills/encore/references/orchestration.md)。
