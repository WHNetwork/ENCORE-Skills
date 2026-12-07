# 本机平台能力报告 — ENCORE v0.4

检查日期：2026-12-07，Windows / PowerShell。开发工作区为 `D:\Users\87323\ENCORE-Skills`；粘贴需求中的 `D:\Users\87323\ENCORE` 未用作写入目标。本次只执行版本/help/文件清单检查，没有发送科研提示、登录、修改凭证或安装 CLI。

## 实际发现

| 检查项 | Codex / GPT | Antigravity / Carbon |
|---|---|---|
| PATH | 找到三个 codex.exe，优先为 OpenAI 桌面包 bin | 未找到 agy / antigravity / gemini 命令 |
| 选中入口 | `%LOCALAPPDATA%\Programs\OpenAI\Codex\bin\codex.exe` | 未发现原生 Agent CLI |
| 版本 | `codex-cli 0.159.2`，实际执行 --version | 本地 app.asar 的 package.json 为 Google Antigravity 2.38.0；外部 version 文件为 44.9.1，不能把二者当成 CLI 版本 |
| 非交互 | exec --help 明确 Run Codex non-interactively | 本机没有可检查 --help 的 Agent CLI |
| 工作目录 | 本地 help 确认 --cd | 运行器未来对已确认 agy 进程设置 subprocess cwd，不编造 --cd |
| 任务输入 | 本地 help 确认 `-` / stdin | 本机未验证；官方独立 CLI 有 stream-json stdin 协议 |
| 输出回收 | --json、--output-schema、--output-last-message | 本机未验证；官方有结构化终结事件 |
| 超时/中断 | 运行器控制进程超时、进程组和进程树；用普通合成 Python 子进程验证 | 同一进程控制层可复用，未用真实 agy 进程实测 |
| 鉴权/真实执行 | 未执行，不能由 help 推断登录有效 | 未执行 |
| 沙箱 | help 有 workspace-write；不能据此证明读访问隔离 | 官方有 sandbox 选项，本机未测试 |

Antigravity 桌面应用实际位于 `%LOCALAPPDATA%\Programs\antigravity`。其 app.asar 的 package 元数据声明 Google、Agentic Desktop Application，未声明 bin；resources/bin 仅发现 language_server.exe。没有把该服务当作公开 Agent CLI 执行。检查了 PATH、该安装树及官方 Windows 默认 `%LOCALAPPDATA%\agy\bin`，未找到 agy.exe。结论仅覆盖被检查位置，不能声称其他磁盘绝不存在 CLI。

Codex help/版本命令成功，但当前受限环境打印“无法清理/创建 ~/.codex/tmp/arg0 别名，拒绝访问”的警告；没有修改该目录或为消除警告提升权限。真实 exec 的认证、网络与会话运行仍待用户实际环境验证。

## 官方机制与本机区别

已实际读取 [OpenAI Codex exec 文档](https://learn.chatgpt.com/docs/developer-commands#codex-exec)。本机 flags 与其非交互说明一致。

[Antigravity 官方 headless 文档](https://antigravity.google/docs/cli/headless/) 说明独立 agy 支持非交互、stdin 与结构化输出；[官方命令参考](https://antigravity.google/docs/cli/reference/) 列出相关 flags。它与已安装桌面应用分开；本机缺该 CLI，不能宣称实际可用。适配器仅在将来本机 help 也确认所需 flags 后启用，解析终结状态时只接受 SUCCESS。

## 本机运行结论

当前默认 **HYBRID MODE**。GPT 可选择 Codex 原生通道；Carbon 需要人在真实 Antigravity 中执行任务包并交回 JSON 与产物。人工通道必须记录实际可用声明；没有声明时案件暂停，不能让 GPT 代替 Carbon。用户也可以把 GPT 设为人工通道，完整手动交接仍使用同一任务/结果契约。

没有执行安装或全局配置变更。以后若用户自行安装并完成独立 agy 首次认证，或使用 `ENCORE_ANTIGRAVITY_BIN` 指向真实原生入口，可重新运行 doctor；两边都通过本机能力检查后可采用 AUTOMATED。`ENCORE_CODEX_BIN` 可明确选定 Codex 原生版本。doctor 不测试模型调用，首次实际运行仍应检查账户/权限/资源并用 --execute 明确开启。

机器探测原始 JSON 保存在忽略目录 `.tmp/v0.4-platform-doctor.json`；可重跑 `python encore.py doctor --verbose` 获取当前结果。日志不会自动上传。
