# cliff 基线探针（2026-12-15，Face C 改道）

gpu-rush 被缺失资产阻断（house bots 全系统缺失，见 gpu-rush-baseline-2026-12-15/），
Face C 改道 cliff——唯一 config + house bots 齐备的未开发 duel 赛道（runs 0）。

## 赛道
- Cliff：race duel（先登顶者胜），match_points 计分
- 未训练基线（check seeds 8-39）：alone(stand) 2.88 s 登顶；vs house:medium **1.00 pts/round（64-0）**
  ——stock climber 已碾压 house:medium，赛道对 house:medium 可能已饱和
- 程序：cliff-climber.json（climb 节点，wz 由 path feed）
- warm start：cliff-climber@1（raw move，vx 0.3）

## 探针配置
| 项 | 值 |
|---|---|
| config | configs/cliff/baseline.py |
| 剂量 | 20 min |
| seed | 1201 |
| TS eval | seeds 100-115，select-best，每 60 s，对手 house:medium |
| 后端 | MLX（fallback 检查） |
| label | cliff-base20 |

## 目的
确立 cliff 基线 + 观察训练动态。注意 house:medium 已饱和（64-0 untrained）——若训练
无提升，价值在于确认饱和 + 提示需换 harder 对手（house:hard）或量边际/时间余量。

## 饱和结论（2026-12-15 实测）
- start_eval（step 0，未训练 cliff-climber@1）：TS seeds 100-115 **32-0 全胜 house:medium**
- in-loop TS eval ×9（254k→7.5M steps）：**9/9 全部 1.00 pts/round（32-0）**
- 判定：cliff vs house:medium 在 warm start 即计分天花板（1.00 上限），训练无提升空间——
  局部信号饱和，Face C 需换 house:hard 或量其他维度

## 仪器教训（本轮新增）
- omp supervision 误报 "exited with exit code 0"：进程实际仍在跑（585s 时仍 14866 sps）。
  **退出通知不可信，以 ps + log mtime + status.json 为准**（与 gpu-rush 的 wrapper 假 exit 0 同类）
- loadavg1 15-16（omlx-server 常驻 + 多用户），sps 14-15k 稳定，已逐 update 披露

## 下一步
- configs/cliff/hard_probe.py 已备：OPPONENT=house:hard（baselines/cliff/house-hard.json 存在，
  kit 路径 sources/duckbench-pkg/package/baselines/）
- base20 跑完后发 1-min hard 探针：start_eval = 未训练 vs hard 胜率（有/无余量的判决性读数）

## house:hard 判决性探针（2026-12-15，cliff-hardprobe，74 s）
- 未训练 cliff-climber@1 vs house:hard：**0.594 pts/round（19W/0D/13L）**——不饱和，有余量
- 训练 18 s 首个 ckpt 即 **0.734 pts**（+0.14）；74 s 运行内后段平台（best 不再变）
- 判定：**Face C = cliff vs house:hard**（真实可测信号 + 官方 match_points 口径）

## 正式基线探针（执行中）
- service cliff-hard20（pid 39060）：20 min，seed 1201，configs/cliff/hard_probe.py
- 判据：select-best ckpt 的 pts/round vs 未训练 0.594 / 1-min 0.734
- 观察点：74 s 内的平台是否被更长训练打破（LR 退火 / 对手从两端出手的多样性）
