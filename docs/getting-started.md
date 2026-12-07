# 开始研究项目

在仓库根运行 `python -X utf8 encore.py doctor`，查看双方原生程序路径、版本与参数能力。它不证明认证或实际模型成功；合成演示无需安装或登录。

新建 research.json：

```json
{"question":"研究问题","goal":"预期目标","research_mode":"STANDARD","materials":[]}
```

materials、registries 的相对路径以 spec 文件目录为基准。研究模式支持 STANDARD、DEEP、OPEN_RESEARCH。capabilities 按 Carbon/GPT 提供能力列表，research_domains 提供领域，registries 按角色指向本机清单；见 [发现与注册](../.agents/skills/encore/references/skill-discovery.md)。

先用 [完整 Mock 示例](project-execution.md) 检查流程。真实项目创建时省略 --mock，每个 AI 命令显式加 --execute；无确认仅提示，无自动安装/登录。程序操作用 --human 与 --statement 记录实际人类指示。

选项见 [CLI](cli.md)，边界见 [适配器](platform-adapters.md) 和 [本机能力](platform-capability-report.md)。完整加载 Skill 包，不把候选存在当作已安装。
