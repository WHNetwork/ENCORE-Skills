# 仓库运行器

此参考适用于同时包含 encore.py 与 src/encore 的 ENCORE 仓库。只复制 Skill 不会安装运行器。运行器使用 Python 标准库；专业 Skill 工具仍在本包 scripts 中。

`python -X utf8 encore.py --help` 查看中性 project 命令。AUTOMATED 通过两个原生 CLI 执行；MOCK 只生成明确合成结果。真实任务必须显式 `--execute`，否则只提示并保持任务状态；`--dry-run` 不写文件或探测平台。

开始前运行 doctor。它只探测安装、版本和 help 参数，不测试认证或模型。任一平台不可用即 PAUSED，不提供人工替代执行通道。

每次尝试创建新 workspace：过滤后的 inputs、task.json（身份/阶段/轮次/输入）、result-schema.json、prompt.md、ENCORE 完整包及路由建议。Agent 只读取获准输入，不读取父项目状态或对方 workspace。汇总任务另有程序例外、运行元数据与原始报告索引。

结果必须匹配 task_id、project_id、agent、platform、stage、round、document_type，report 使用指定模板；提供 model/model_version、artifacts、skill_invocations、progress（无则 null）。补充/联合必须提供全部五项进展。每个实际 Skill 尝试的 JSON 记录须有唯一 ID、正确项目/身份/阶段及独立验证状态；选中的 Skill 未执行也需 SKIPPED 等实际记录。

Antigravity 用一次 headless JSON 请求，只接受 SUCCESS envelope 内 response 的 ENCORE 对象。Codex 用非交互 exec、stdin 提示、指定 cwd/schema、output-last-message。两者均有进程超时、stdout/stderr 和错误记录。

project.json 是唯一状态。TASK_STARTED 先保存；报告接收后将任务提交和报告索引一起原子保存。未完成任务经人类确认后 `project run ID --retry`，原生另加 --execute；RUNNING 先用 `project resume ID --confirm-stopped TASK-ID --human NAME --statement TEXT` 确认旧进程已停止。已提交任务跳过，不自动重新附着旧进程或重建状态。

研究流程、隔离、模板及人类规则分别见 [architecture](architecture.md)、[workflow](workflow.md)、[governance](governance.md)。没有真实双 CLI 行为验证时，应明确报告 Mock、合成进程与本机参数探测的范围。
