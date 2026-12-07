# 本机能力探测 — v0.4.1

日期：2026-12-07。仅版本/help，无模型请求、登录、安装或全局设置变更。

| 项目 | Antigravity / Carbon | Codex / GPT |
|---|---|---|
| 路径 | C:/Users/87323/AppData/Local/agy/bin/agy.exe | C:/Users/87323/AppData/Local/Programs/OpenAI/Codex/bin/codex.exe |
| 版本 | 1.5.25 | 0.159.2 |
| help 探测 | --help | exec --help |
| 确认参数 | -p、--output-format json、--json-schema、--sandbox | --cd、--output-schema、--output-last-message、--sandbox、--ephemeral、--json、stdin - |
| 认证 / 模型执行 | NOT_TESTED | NOT_TESTED |

agy 不在本次 PATH 查询结果中，但默认 Windows 安装位置存在，适配器优先检查该路径。Codex 版本/help 伴随 .codex/tmp/arg0 清理或别名创建权限警告；探测成功，本次未改变该目录或配置。

doctor 的 AUTOMATED 仅表示双安装和必要参数探测通过，不证明认证、配额、网络、实际 Skill 加载或模型调用成功。首次真实研究须用户明确 --execute 并检查日志。

本次行为验证均为 Mock、合成 envelope 和本地 Python 子进程；不能当作真实双平台实测。输入过滤无 OS 强制读隔离。历史能力描述不代表当前安装情况。
