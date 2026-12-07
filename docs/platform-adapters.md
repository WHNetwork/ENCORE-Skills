# 原生平台适配

两个原生适配器共享 ENCORE 结果契约，采用各自本机 help 确认的参数。命令使用 argv、shell=False。AUTOMATED 需要双方安装与参数探测通过；MOCK 仅合成测试。真实 AI 任务须 --execute。

Antigravity 优先 %LOCALAPPDATA%/agy/bin/agy.exe，同时支持 PATH、~/.local/bin/agy 或 ENCORE_ANTIGRAVITY_BIN：

```text
agy -p PROMPT --output-format json --json-schema result-schema.json --sandbox
```

以 workspace 为 cwd，一次 JSON 输出。仅接收 status=SUCCESS，response 必须解析为 ENCORE 对象，再检查身份、模板和产物。认证错误、非零退出、无效 envelope、缺输出均报错，保留 stdout/stderr。

Codex 支持 PATH、默认 OpenAI/Codex/bin/codex.exe 或 ENCORE_CODEX_BIN。保留非交互 exec、stdin 提示、--cd、--sandbox workspace-write、--ephemeral、--json、--output-schema、--output-last-message。最终结果来自 result.json，stdout 事件流不是正式报告。

Windows 探测只启动原生 .exe/.com，不经 shell 启动包装脚本。双方都有进程超时、日志与身份契约，不强套统一参数。doctor 检查版本/help 退出码和必要参数，不能证明认证或模型成功。见 [本机能力](platform-capability-report.md)。
