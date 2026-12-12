# GPT 商量稿 v1：把 NotebookLM 接入 DuckBench Sprint 攻坚（2026-12-12）

标记：NBPLAN-1（请在回复开头回显此标记）

## 已核实事实

1. 目标笔记本：Google NotebookLM「Microduck 具身智能平台与仿真评测指南」，PRO 账号，当前 9 个来源（用户今日备好）：
   - Awesome-MicroDuck/README（GitHub）
   - craigm26/duck-studio（ONNX 策略检查器）
   - craigm26/microduck-ball-challenge（HF Datasets）
   - Deep Research 报告：DuckBench 竞赛与 RL 评估完整知识库（文件）
   - DuckBench: robot-duck competitions for AI agents（官网）
   - craigm26/duckbatch（批量 RL：小显卡多尝试、预注册 kill order 剪枝）
   - craigm26/duckbench（MuJoCo + Pollen 策略 HTTP 服务、Stairs/Ball harness）
   - https://duckbench.app/skill.md
   - Microduck Studio docs
2. 调用链已打通一半：开源 CLI `teng-lin/notebooklm-py` 本地从 0.3.3 升到 0.8.7（GitHub 最新），命令面含 `source add/list/guide/fulltext/search`、`ask --json`（带引用）、`generate report/mind-map`、MCP server。旧 profile 登录态已过期，正在 `notebooklm login` 重新登录；浏览器 UI 通道（用户 Chrome 已登录）可兜底。
3. 本仓知识库现状：`kb/` 约 70 篇 md（K01–K73）+ `kb/data/*.jsonl` 机器登记（645 实体/546 关系，validate/selfcheck/sweep 三闸）。纪律：登记册是权威、推翻靠 supersession 不改史、外部结论须机械复核后才入册。
4. Sprint 状态：榜首门槛 ≤2.1692 s，我方确认带 2002–2385 seeds、本地确认值 2.2287 s；DG-14 黑盒搜索在跑（gen 44+/150）。GPT R4 已裁：刹车因果 A2 NOT IDENTIFIED、cadence A3 HYPOTHESIS、basin A3 NOT ESTABLISHED。

## 待商量的问题

Q1 角色分工：NotebookLM（外部源+我方资料的 grounding 问答/综合）、本仓 kb 登记册（证据权威）、GPT 评审（裁决）三者边界怎么划？哪些问题该问 NotebookLM 而不是直接查 kb？

Q2 上传什么：候选三档请裁一档并说明理由——(a) 最小探针 1 篇（K73 当前状态）；(b) Sprint 精选包约 10 篇（K62/K63/K64/K66/K68/K69/K70/K71/K72/K73 + decisions + RESULTS）；(c) 全 kb md 镜像约 70 篇。注意过期结论稀释与引用粒度。

Q3 问什么：请拟一组首轮跨源问题（外部源 × 我方证据交叉），例如 duckbatch 的 kill-order/pruning 对我方 DG 搜索预算有无可迁移规则、skill.md 协议与我方 panel 口径有无冲突、Awesome-MicroDuck/Studio docs 对 actuator 预算（K71）的增量信息。用英文问（CLI 中文易超时）。

Q4 验收：上传后用什么已知答案探针验证引用真实性（grounding 抽检）？NotebookLM 回答出现幻觉桥接时如何处置、是否允许直接引用入册（我方倾向：只作假设来源，必须机械复核）？

Q5 节奏与停机：与正在跑的 DG-14 搜索、以及 R5 收口轮如何排程？什么信号出现即停用 NotebookLM 路线（DEAD_END）？

请按 Q1–Q5 分节回答，每节给结论 + 一句理由；Q2 必须明确选档。
