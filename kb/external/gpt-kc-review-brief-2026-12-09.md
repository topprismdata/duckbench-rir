【KC 评估 + 第 7 轮引用核对评审请求】

背景：我们的 DuckBench RL 比赛知识库（KB）有 55+ 篇实验笔记（Markdown）+ SQLite/JSONL 事实存储。此前 GPT 深度研究产出 K39（Saucer，13 篇文献表）与 K40（Steps，文献表）。现在做第 7 轮独立核对：用 arXiv API / Crossref / PubMed / Semantic Scholar 逐条查 KB 全部 46 条论文引用，三态判定（VERIFIED / NOT_FOUND / BLOCKED），每条带 verified_at 时间戳 + registry 返回证据落盘缓存（fail-closed：BLOCKED 不等于已验证）。高风险项：K40 的四个 2026 arXiv ID（2601.10365 FastStair、2605.09944 台阶几何条件化、2510.12346 PolygMap、2611.23916 ReLoco）——尤其 2510.12346 编号疑似顺序捏造；另有 "To the Max: Reinventing Reward in RL"（声称 ICML 2024，作者 Veviurko/Boehmer/De Weerdt）与 Agarwal 2021 的 venue 写成 psc-g.github.io。

我看谷歌 Knowledge Compiler（github.com/GoogleCloudPlatform/knowledge-compiler，OKF v0.3，Apache-2.0，v1.3.2）：把幻灯片/PDF/文档/会话编译成 Markdown wiki + 3D 图谱，给 coding agent 跨会话持久记忆；带 vault-lint --strict 校验、verification freshness（verified[].at >= generated.at，笔记生成后未重验即 stale，fail-closed）、tri-state vault-correct 事实清扫、superseded_by 弃用链、raw/ 不可变证据层。

我的结论：① 不采用工具本体——它以 Markdown wiki 为中心，与我们 SQLite 权威架构冲突，且你 2026-12-02 裁决已定"保留三层存储、不重建 KB"；② 但吸收它的 verification-freshness 纪律——每条引用带 verified_at，笔记生成时间晚于最后验证时间即视为未验证（fail-closed），这正是 K39/K40 文献引用缺失的机制（深度研究产出从未被独立核验过）；③ 它的 tri-state 事实清扫 + superseded_by 弃用链映射到我们的引用修复流程：错误引用不静默改写，标 NOT_FOUND 后另找真论文记 superseded_by。

请评审：A) 第 7 轮核对方案有无方法论漏洞（registry 选择、标题匹配判据、MISMATCH 处理）？B) KC"吸收纪律、不采用工具"的结论是否成立？C) K40 四个 2026 arXiv ID 若 API 查无记录，直接标 NOT_FOUND（疑似捏造）并从 KB 移除，还是先 web search 找真论文再定？D) 审计还应补充什么（例如引用与 claim 的语义匹配度，而不只是存在性）？
