# E11 Sprint 首米 launch-bonus 训练（已授权执行）

> **授权**：用户 2026-12-10/11 明确「我没限制你的预算 也没限制你提交」＋「开始」。本文件是**执行记录**，
> 不是待批审批——训练已在跑。此前 E10 spec §7 要求训练侧动作「另立 spec」，此件即该 spec；用户直接授权覆盖了
> 「先冻结再问」的等待，故不再回来求第三次确认。

## 实验（运行中）
| 项 | 值 |
|---|---|
| 臂 | sprint，**launch-zone progress bonus**：`configs/sprint/sprint_lb.py`，`w_launch=2.0`（首米 `disp_x<1.0` 内 progress 有效权重 3.0→5.0） |
| 动机 | K55：时间赤字 86% 在首米；K59：起步区奖励**水平**≈cruise 1/4；重跌倒惩罚(~-850@t=0)使起步保守 |
| init | `submissions/r38_sprint_sn3/ckpt.pt`（best-by-TS **2.28 s**） |
| warm start | `submissions/r38_sprint_sn3/policy.mlp.json`（r20_sprintf80 已不在，改指现存 best） |
| 时长 | 240 min，`--detach`；in-loop TS eval every 30 s，`select=best` |
| label | `r40_sprint_lb`（r39 因 WARM_MLP 缺文件 3 s 崩溃，作废） |

## 验收门（冻结）
- 官方 **best-half TS eval 必须优于 2.28 s**（当前最好）才提交；否则不提交、回报。
- **提交允许**（用户未限制）；不发布权重之外的多余动作。

## 预算
- **无上限**（用户授权）。小时级训练窗口；训练期间可并行 E10 A-I/A-II 零训练诊断，勿空转。

## 终态
- `IMPROVED_AND_SUBMITTED`（best-half < 2.28 s 且已提交）/ `NOT_IMPROVED`（不提交，回报 best）/ `CRASHED`。