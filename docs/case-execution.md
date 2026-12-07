# 案件运行：Mock、HYBRID 与真实 CLI

先 `python -X utf8 encore.py doctor`。本机推荐 HYBRID，详见 [实际能力报告](platform-capability-report.md)。以下示例不由本次开发自动执行真实 AI。

## 1. 案件规格

新建 spec.json（下例无真实数据）：

```json
{
  "question": "研究问题",
  "goal": "预期研究目标与成功条件",
  "scope": "研究范围与排除项",
  "research_mode": "STANDARD",
  "literature": [],
  "materials": [],
  "resources": "可用数据、实验资源、预算与时限",
  "constraints": "具体技术限制",
  "registries": {},
  "capabilities": {},
  "research_domains": [],
  "skill_permissions": {}
}
```

materials 接收文件路径，保存只读输入快照；目录项目可按所需文件明确列出。CLI 相对材料与注册表路径以 spec.json 所在目录为准。registries 可分别给 Carbon/GPT 的 v0.3 注册表；capabilities 按角色提供本任务真实需求，不能按示例固定。skill_permissions 仅在本平台实际依赖/权限已核实后设 true。缺 Skill 时明确自身能力替代，不自动安装。

## 2. 无 AI 模拟

```powershell
python encore.py case create --spec spec.json --id SYNTHETIC-DEMO --mock --human "你的姓名" --statement "运行合成流程，不作真实研究"
python encore.py case investigate SYNTHETIC-DEMO
python encore.py case prosecute SYNTHETIC-DEMO
python encore.py case unseal SYNTHETIC-DEMO
python encore.py case supplement SYNTHETIC-DEMO --human "你的姓名" --statement "执行本轮合成补充"
python encore.py case joint SYNTHETIC-DEMO --human "你的姓名" --statement "基于已有成果合成联合探索"
python encore.py case prepare-trial SYNTHETIC-DEMO --drafter carbon --human "你的姓名" --statement "指定 Carbon 起草模拟卷宗"
python encore.py case trial SYNTHETIC-DEMO --human "你的姓名" --statement "开始模拟审理"
```

此时 WAITING_FOR_HUMAN_VERDICT。只有你实际决定后才执行 verdict，再 archive；Mock 不会自动作裁决。合成材料不作为真实科研证据。

## 3. 本机 HYBRID

创建真实案件时省略 --mock。先在真实 Antigravity 打开独立会话，再记录可用声明：

```powershell
python encore.py case attest-platform CASE-ID --agent Carbon --human "你的姓名" --statement "已确认 Carbon 的真实 Antigravity 会话可运行本案"
python encore.py case investigate CASE-ID --execute --timeout 900
```

--execute 只允许已核实原生通道执行；本机 Carbon 仍生成人工包，GPT 才通过 Codex 原生入口尝试。需要两边均人工时，创建时加 --manual-agent GPT。未给实际人工可用声明时暂停；attest 后 resume，再重新发起原节点。

从 status 提供的 workspace 取得 task.md、task.json、result-schema.json、inputs/、.agents/skills/encore/，把**这个过滤后的目录**交给对应平台。不要交完整案件根、case.json、checkpoints 或另一方工作目录。让 Agent 按 schema 返回 result.json 与真实产物，保留实际平台/模型信息。

```powershell
python encore.py case submit CASE-ID --task TASK-ID --result "返回目录/result.json" --human "你的姓名" --statement "确认这是该任务在对应真实平台产生的返回包"
python encore.py case status CASE-ID
```

检察提交同样操作；单份结果不会解封。共同探索先收 Carbon 贡献，再 case run 生成 GPT 包。指定单方补充的复核也在首方交回后才生成另一方包。材料和原始记录随提交冻结，模板不能用“已完成”摘要替代。

## 4. 庭审、恢复、导出

无指定者 prepare-trial 会停在 WAITING_FOR_DRAFTER；再次明确 drafter 后执行。trial 只展示卷宗并进入等待，不作科学采纳判断。question、supplement、joint 可由人类继续指定。

意外中断先 status/resume，确认旧进程停止再 retry；详见 [恢复说明](orchestrator.md)。完整 ZIP 只交人类保管；给某角色的材料应 `export --agent`，不能因案件整体可导出而泄露仍封存的检察。
