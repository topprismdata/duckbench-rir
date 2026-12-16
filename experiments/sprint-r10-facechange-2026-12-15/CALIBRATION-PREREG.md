# Sprint R10 暴露阈值校准预注册（独立冻结，2026-12-15）

依据 GPT R4 P0-1 裁决：校准 run 属于数据驱动的实验标定，必须独立冻结、单列账本，
不得隐形消耗正式预算。本文件在校准 run 发射之前写定。

## 校准配置

| 项 | 值 |
|---|---|
| config | `configs/sprint/r10_clip28f.py`（B 臂配方，sha 8bba1724…） |
| warm start | stock walker（mv_f37c68365a05，同正式臂） |
| seed | **1999**（与正式 A/B 臂 seed 1201 不相交） |
| 剂量 | 5 min 墙钟，`--device` 缺省（MLX，fallback 检查同正式臂） |
| 仪表 | DUCK_R10_EXPOSURE=1 |
| 产物 | 逐 update exp 记录（含 sum_dr / E_B / 区间计数 / eps 归属） |

## 阈值生成规则（写死，防止事后操纵）

1. 若校准 run 出现非零暴露：记录暴露时间分布与 E_B 实测值，正式阈值**保留 v4 设计值**
   （累计暴露 ≥10⁴、≥25% updates、≥20% episodes、E_B ≥0.01），实测值仅作为
   「设计值与经验分布的距离」披露，不据此调低或调高阈值。
2. 若校准 run 零暴露（0.75 m/s 起步大概率如此）：**保留预定设计值，声明未经经验
   标定**（GPT R4 原文规则），不得把暴露门降低至接近零。
3. 校准产物**不得**成为正式 A/B 臂的初始权重，**不得**参与候选选择；run 目录以
   `r10-calib-` 前缀命名并登记于资源账本。

## 资源账本

- 正式 A/B 预算：120 min（另计）
- 本校准：5 min（单列，不计入 120 min）
- 已发生的工程验证：r10-smoke-instr 1.76 min（112 s，已登记）

## 执行记录（发射后填写）

（待执行）

## 执行记录（2026-12-15 回填）

- run：`r10-calib-1999`（home/runs/r10-calib-1999），config r10_clip28f / seed 1999 /
  5.27 min 墙钟（train_s 301.6）/ MLX（fallback=None）/ DUCK_R10_EXPOSURE=1
- 结果：**零暴露**——6,963,200 transitions、30,764 episodes 结束、exposed steps=0、
  gt25/b25_28/ge28 全 0、sum_dr=0、E_B=0；850/850 updates 无暴露（first_step 全 -1）
- 按本预注册规则 2：**保留 v4 设计值**（累计暴露 ≥10⁴、≥25% updates、≥20% episodes、
  E_B ≥ 0.01），**声明未经经验标定**；不把暴露门降低至接近零
- 机制注记：stock walker 0.75 m/s 起步，5 min 内策略远未进入巡航速度区——这正是
  formative 臂「第一分钟就抬 clip」假设成立的先决条件未满足的实证；正式 30 min 臂
  的暴露是否充分由门 2 判定，本校准只证明**当前仪表能在零暴露时如实报告**
- 资源账本：+5.27 min（单列，不计入 120 min 正式预算）；产物不进入正式 A/B 血统
