# K138 — owner 裁决「不设预算」：训练机时上限解除（2026-12-26）

**类型**：owner 决策记录。**触发**：owner 在看到 wheel 家族 4 连负关闭、合并台账 8409.37 min
超 8400 cap 9.37 min、R11 拒绝一切新训练段后，裁决 **「不设预算！！！」**（原话）。

## 1. 决策

- **内容**：训练机时不再设上限。`DEC:budget-no-limit-2026-12-26`（`decided_by: user`）。
- **操作化（同日更正）**：`duck-rl/budget.json` `limit_minutes: null`（两侧字节一致，sha `cec62479…`）——
  kit 原生"无上限"编码：计量照常、不再拦人；`validate_budget` R11 **原生接受 null**
  （`if limit is None: return errs`；null-cap 的 df0bf802 窗口实跑数周）。
  本件初稿曾写 `1,000,000.0` 并称"R11 硬性要求数字 cap（null 直接拒）"——该理由**不成立**，属同日自写行错误，
  依 K131-ADDENDUM-1 先例就地更正并留此更正行；1e6 编码字节（`b98876ab…`）由 DEC 的 verification_note 与 git 历史
  留存为前一版本锚。对任何现实剂量（当前 8,409 min），null 与 1e6 等效。

## 2. 上限谱系（终版）

| 日期 | 上限 | 依据 |
|---|---|---|
| 2026-11-27 | 1300 → 1717 | 用户批准 |
| 2026-11-29 | → 2050 | `DEC:K26-budget-raise` |
| 2026-12-26 早 | → 6000 | `DEC:K26-budget-raise-6000`、K57 |
| 2026-12-26 午 | → 8400 | `DEC:P1-budget-raise-8400`、K135/K137 |
| **2026-12-26 晚** | **→ null（= 不设预算；初稿一度 1,000,000，见 §1 同日更正）** | **`DEC:budget-no-limit-2026-12-26`、本件** |

## 3. 影响

- R11 不再阻塞任何新训练段；R8-P pilot / 预注册纪律**不变**（质量门与预算无关）。
- K137 §6 的"R12 null 例外是否禁止"遗留项：owner 用行动选择不设上限，该问题关闭。
- 计量照旧：每次训练仍入台账；第三 worktree 346 行是否并入合并台账不再影响训练放行，
  仅影响历史口径（仍待 owner 顺手裁决，非阻塞）。

## 4. 关联

- DEC 机器记录：两侧 KB `DEC:budget-no-limit-2026-12-26`；`duck-rl/budget.json`（`b98876ab…`）。
- main 侧人类可读件：`kb/K58b-budget-no-limit-2026-12-26.md`（main 无 K138 编号空间，K58b 避让 wt K59 碰撞）。
