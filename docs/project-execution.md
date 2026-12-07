# 完整合成执行示例

research.json 含 `{"question":"合成问题","goal":"验证流程"}`。以下全为 MOCK，无科研结论或真实模型调用。

```powershell
python -X utf8 encore.py project create --spec research.json --id PROJECT-demo --mock --human "研究者" --statement "创建合成项目"
python -X utf8 encore.py project research PROJECT-demo
python -X utf8 encore.py project review PROJECT-demo
python -X utf8 encore.py project release-reviews PROJECT-demo
python -X utf8 encore.py project follow-up PROJECT-demo --human "研究者" --statement "补充检查边界条件"
python -X utf8 encore.py project joint PROJECT-demo --human "研究者" --statement "联合探索替代方案"
python -X utf8 encore.py project prepare-summary PROJECT-demo --organizer GPT --human "研究者" --statement "指定 GPT 整理"
python -X utf8 encore.py project human-review PROJECT-demo --human "研究者" --statement "开始评审"
python -X utf8 encore.py project question PROJECT-demo --agent Carbon --human "研究者" --statement "说明分歧"
python -X utf8 encore.py project decision PROJECT-demo --decision ADOPT_JOINT --reason "仅为合成决定" --human "研究者" --statement "采纳合成选项"
python -X utf8 encore.py project archive PROJECT-demo --human "研究者" --statement "归档"
python -X utf8 encore.py project export PROJECT-demo --output demo-human.zip --human "研究者" --statement "导出人类归档"
```

每轮 follow-up / joint 后等待新的人类指示。A 模式在 CREATED 时先生成独立报告，再次 joint 开联合批次；B 明确 --mode DIRECT_JOINT，记录独立预研例外。直接联合后先 review、release-reviews 再汇总，除非人类另行授权整项目审查例外。

真实项目省略 --mock，对 AI 命令逐次加 --execute。先看 [本机能力](platform-capability-report.md)，失败如实暂停，不生成虚假报告。中断见 [运行器](orchestrator.md)。
