# K59 — Sprint 奖励反事实审计首跑（Task 2 / BLK-04）· 探针 H-R1 语义缺陷 · 撤回我方 spec v1

日期：2026-12-10 · 证据包：`duck-rl/kb/evidence/e09-reward-audit-2026-12-10/`
生成器：`duck-rl/tools/e09_reward_audit_three_arm.py`（新增，跨臂合并层）+
`duck-rl/tools/e09_reward_probe.py`（**既有 Task 2 探针**，本次仅抽取一个纯函数 `per_step_speed_alignment()`，主流程输出不变）

## 0. 先记事件本身：正典里早就有这个审计，我方曾重造（已撤回）

K58 §8 之后我方写了 `duck-rl/docs/specs/2026-12-10-sprint-reward-counterfactual-audit-v1.md`，
**重新设计**了奖励反事实审计。**这是重复劳动，且设计更弱**——正典里早已存在：

| 正典件 | 内容 | 状态 |
|---|---|---|
| `duck-rl/docs/plans/2026-12-10-e09-sprint-launch.md` **Task 2（BLK-04）** | 冻结接口 + 冻结判据 + 七个冻结测试名；"Report H-R1 and H-R2 separately: same-seed ranking inversions among trajectories with earlier first meter **and** earlier overall finish" | 早已冻结 |
| `duck-rl/tools/e09_reward_probe.py`（commit `283b2ca` / `435e8b8`） | `score_reward`（训练口径：r_k = dt·Σ w_i·f_i；区分未折扣与 Σγ^k r_k；γ 从配方读）· `analyze_contrast`（H-R1/H-R2）· `audit_episode` · 逐步 vx 对齐 | **早已实现 + 单测通过** |
| `duck-rl/tools/test_e09_reward_probe.py` | 7 个测试：终局缩放/折扣、零方差⇒UNRESOLVED、DNF 不算快完赛、原生 reward trace 对账、终局只计一次、跌倒项移除不变性 | 早已存在 |

**探针从未被运行过**：其 docstring 自称 "E09-P2 reward counterfactual audit (GPT lever 2)"，
但 E09-P2 / K55 / K56 三份文档里 grep 不到 `reward_probe|H-R1|H-R2` 的任何记录，`home/evals/`
下也没有它的产物 ⇒ **实现完成、从未执行**。

**我方 spec v1 的两处错误**（不止协议细节）：
1. **重复实现**：把仓库里已冻结 spec + 已实现 + 已单测的 Task 2 重新设计了一遍（违反
   "复用既有模式、勿造第二套约定"）。
2. **测量轴更弱**：v1 用**episode 级**跨轨迹 Spearman；探针 docstring 早已写明这条路走不通
   ——"sn3's episode finish times span only ~2.28–2.35 s, so an episode-level
   return-vs-finish_time correlation has ~zero variance and **can only yield a null**"。
   v1 的 T1 因此注定是空结果；探针的**逐步**对齐才是 PRIMARY。

⇒ **spec v1 已撤回**（见 §4）。本轮只做两件事：跑既有探针，并补它缺的一层（跨臂合并）。

## 1. 实测结果（24 次重放，dev 池 8–15，0 训练，未动权重，未提交）

| 指标 | sn3 | A1 | B1 |
|---|---|---|---|
| 完赛 / 跌倒 | 8/8, 0 跌 | 8/8, 0 跌 | 8/8, 0 跌 |
| **逐步 reward vs 前向速度（Pearson r）** | **+0.197** | +0.193 | +0.197 |
| 探针冻结判据 | reward RISES with speed | 同 | 同 |

- **跨臂 H-R1-OBJECTIVE（plan 措辞）**：**0 inversions / 8 pairs** ⇒ 本池上**没有**"更快、
  更早完赛的干净轨迹反而拿到更低回报"的情形。
- **跨臂 H-R2（跌倒分层）**：**0 pairs**（三臂都不跌倒）⇒ **不可判定**。
- 探针裁决键 `UNRESOLVED` 的含义是"无跌倒 ⇒ 无对比"，**不是**"速度对齐性未判定"。
- 跌倒项整形（由 `REWARD_PARAMS` 推得，**非实测**）：t=0 跌倒 **−850/步**、t=15 **−475/步**、
  t=30 **−100/步** ⇒ 前置跌倒代价是后置的 8.5 倍。
- 跨臂打分前提已核：两 config 的 `REWARD_PARAMS` **完全相同**（仅 `DESIRED_KL`/`WARM_MLP` 不同，
  优化器侧），工具在不一致时 **fail-closed**（退出码 2）。

## 2. 工具层缺陷：探针的 H-R1 在 clean 分层结构恒为 0（结论之前先记）

`analyze_contrast` 统计的是"当前奖励与**替代奖励**（去掉跌倒剩余时间项）对同一对的排序是否
相反"。但替代奖励的加回项正比于 `fell` ⇒ 在 `clean_finish` 分层上**当前 ≡ 替代**
（实测：sn3 seed 8/9 `delta +0.000`）⇒ `cur_flip == alt_flip` 恒成立 ⇒ **该工具的 H-R1 在
clean 分层无法计到任何 inversion**，无论数据如何。

⇒ 它回答的是"去掉跌倒剩余时间项会不会改变排序"，**不是** plan 措辞里的"排序反转"。
本次**未改动既有探针的实现**（plan 已冻结），而是并列报告两个口径：
- `probe.analyze_contrast` 的 H-R1 / H-R2（原样）；
- `hr1_objective_inversions`（本仓新增，按 plan 措辞直接计算：同 seed 内、更快且更早完赛的
  干净轨迹对中，当前折扣回报更偏好**较慢**者的对数）。

**这本身是"测的东西≠要测的东西"的一例**：若照探针原样只看 H-R1，会得到一个"0 反转 ⇒ 目标对齐"
的**假绿**。

## 3. 结论边界（能说什么 / 不能说什么）

**能说**：
- 在 dev 池 8–15、三臂、干净完赛轨迹上，**奖励与前向速度正相关**（三臂一致），且**不存在**
  "更快更早完赛 ⇒ 更低回报"的排序反转 ⇒ **"奖励把更快起步罚掉了"这一假设在本池上不被支持**。
- 因此：**首米物理干预没有被奖励错配挡住**（此前它是唯一的前置门）。

**不能说**：
- **H-R2 仍不可判定**：三臂都不跌倒 ⇒ 前置跌倒的巨额惩罚（−850/步）这条"起步保守"通道
  **仍未被检验**。探针自带的告诫成立："Testing it needs a faster/fall-prone gait, not sn3."
- 逐步相关是**步级统计**（跨 episode 汇总步），**不是** per-episode 因果结论。
- 样本量：8 个种子 × 3 臂；无统计检验、无 CI ⇒ 这是**筛查性**证据，不是结论性证据。
- 非官方计分口径（Python 环境重放），与 TS 榜分无关。

## 4. 对我方 spec v1 的处置：撤回

- `duck-rl/docs/specs/2026-12-10-sprint-reward-counterfactual-audit-v1.md`（commit `552ea66dfb`）
  **撤回（WITHDRAWN）**：重复实现 + 测量轴更弱（episode 级 Spearman 对 sn3 注定空结果）。
- 撤回理由与替代件：本 K 文档 + 证据包 + 既有 plan Task 2 + 既有探针 + 新增合并层工具。
- 该 spec 从未批准执行（状态本就是 DRAFT），因此**无预算被消耗、无实验被作废**。
- 我方 Decision `DEC:lever-map:consult-r1` 关于"按修正版 spec 执行"的表述同步更正为
  "按既有 Task 2 设计与既有探针执行"（见 KG 登记）。

## 5. 下一步（按证据强度排序）

1. **H-R2 仍是唯一未判定项** ⇒ 需要一个**会跌倒的快策略**（更快/更激进）才能把跌倒分层做实；
   在拿到之前，不得声称"起步保守已排除"。
2. 若要提高 H-R1/H-R2 的统计强度：**扩种子**（8–39）而不是扩臂——但这会消费复核池 16–39
   （E09 终态已封，池未消费），须显式授权。
3. **首米物理干预**（K58 §2.3②）的前置门已不再是"奖励对齐"，而是：a) 本文档 §3 的边界；
   b) 干预不得先杀死步态；c) 官方 best-half + 配对 CI 口径。**另立 spec + 另批预算**。
4. Wheel P0-01 优先（K58 §8.3），PLAN P2 减速诊断与 P0-02 并行。
