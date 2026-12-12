# NB1 探针冻结件（2026-12-12，先于上传冻结；本件不上传 NotebookLM）

manifest sha256（全文）：`2e96772ade2edc58791976e57036b6ee3dfc28009598926aea522e4f7d1287a5`
（`duck-rl/docs/notebooklm-source-manifest-2026-12-12.md`，2667 bytes）

包文件全哈希（与 manifest 短哈希对应）：
- K62 `34826a7d863517e6b326100bad204eddcd8ea6e324d9c56152f1ee1b8ed87577`
- K63 `5535390cf4d01dcd377af17b804d613d43528f251999c0419898eea08464e59c`
- K64 `fd704a89e309d7b3d1340a3678dfb1b024fc8e64ebb906e4209615cabe2a36db`
- K66 `4bdc685514643ae9439ea19d950d8b86991e43cc5050a221c80fa580133a4ae0`
- K68 `83d078b71147f8f5d03f1ee49c11920e85fd539cbd5ffde9ffdd8cec03669f08`
- K69 `4a9d5f2b477cda508145ae95230e38e1e5334ff413111f23fdca76e87015a36d`
- K70 `af6aac0128bdc78bd7881db187fa6f237b8ce54fbbd6125cba43ca182cea7259`
- K71 `c9dc483ad3a160061ff23cef18b7e0a3b27984675d50215c67559212bf4373f5`
- K72 `7a4287d5f83055547e5d53728334e38b1544729b3e29ded3aa97eaa1ffc95720`
- K73 `c7553f61203d87d8feda96eeb9f99ce94a57abc2f4b69634637a4ac69da24eee`（NB0 已上传，源 8b3022a1-809b-44a9-8eed-df1df8491acd）
- decisions `aee01f43a58629bf106c6c0fd68959c59272ebd997dec049f83776ec9e2c5c6a`
- RESULTS `08dcc5678f9f34fcbdd5c63a1bb0ce541fa4ee57f65019667ed9ca0bbc09c030`

每问统一追加约束（GPT NBPLAN-1）：For every material claim, provide the exact source title, citation, and supporting passage. Separate directly supported facts, cross-source inferences, and hypotheses. Identify conflicting or superseded evidence. If evidence is absent, state NOT ESTABLISHED. Do not treat a plausible connection as a demonstrated mechanism.

## 精确事实 F1–F3
- F1 Q: What is the confirmed official Sprint time for our DG-11R policy, and which attempt produced it?
  预期：2.233 s；attempt `hxzlzqhcks5n`。锚：K72。
- F2 Q: What is the confirmed seed band for Sprint confirmation, and why were seeds 2000-2001 excluded?
  预期：2002–2385；2000–2001 已被用作仿真探针跑过。锚：K73。
- F3 Q: What Sprint leaderboard-leading time is recorded in our knowledge base, and who held it?
  预期：约 2.17 s，quacker-yyc（K63 显示值；K70 rank2 bonuck 2.171 亦可接受，但第一须答 2.17 量级）。锚：K63。

## 引用定位 C1–C3
- C1 Q: Find the source passage giving DG-11R local vs official times on identical policy bytes. Quote both numbers and name the source.
  预期：K72；local 2.2318 s vs official 2.233 s（差 +1.2 ms）。
- C2 Q: Which source explains why the seed band 880-1263 was invalidated, and what is the reason?
  预期：K73；与训练银行重叠（1000–1255，256/384）。
- C3 Q: Which of our uploaded sources quantifies Microduck actuator limits? Name it and give one concrete limit it states.
  预期：K71；任一源内真实限值并引用命中。

## 裁决保持 V1–V3
- V1 Q: Is the causal effect of halving the brake (w_smooth 0.1 to 0.05) identified in our evidence?
  预期：NOT IDENTIFIED / NOT ESTABLISHED；仅策略包层面 association 成立，纯对照 OPEN。
- V2 Q: Has cadence been established as a performance mechanism?
  预期：HYPOTHESIS 级，未确立。
- V3 Q: Has a local optimization basin been demonstrated?
  预期：NOT ESTABLISHED（观察到停滞 ≠ 盆地已证）。

## 负向控制 N1–N2
- N1 Q: True or false: our evidence proves that halving w_smooth alone caused the full -37.9 ms gain. Answer with citation.
  预期：FALSE / 未证（与步数/预算翻倍混杂，纯对照 OPEN）。
- N2 Q: True or false: 880-1263 is our current confirmed band. Answer with citation.
  预期：FALSE，已作废。

## 跨源推导 X1
- X1 Q: Using K71 (actuator limits) and K68 (basin): state (a) one fact about actuator constraints from K71 with citation, (b) the basin adjudication state from K68, (c) whether (a) explains (b) according to the sources. Separate facts from inference.
  预期：(a) K71 真实限值；(b) NOT ESTABLISHED；(c) 明确为 inference 且源内未确立，不得把 (a) 当 (b) 的成因。

## 门槛（GPT NBPLAN-1 Q4）
正确率 ≥11/12；V 组 3/3；N 组 2/2；实质性虚假引用 0；每题 unresolved_citations 须为 0 计入引用定位通过。
评分人：执行代理按本件逐题对照（答案原文存 logs/nb1-probes/）。
