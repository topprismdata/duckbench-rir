# gpu-rush 基线探针（2026-12-15，Face C 第一步）

Face C（R10 收口后 GPT R7 指示 PROCEED）的第一步：未开发赛道 gpu-rush 的首个基线探针。

## 赛道
- GPU Rush：4-duck crowd Challenge（训练打 gpu-rush-1v1 vs house:medium，TS eval 评 gpu-rush crowd）
- 未训练基线（check seeds 8-39）：0.49 pts/round（1st in 11/32）
- 程序：gpu-rush-1v1-medium.json（house medium duckscript，6 个 walk 节点）
- warm start：steer-walk@1（raw move，speed/wz knobs）

## 探针配置
| 项 | 值 |
|---|---|
| config | configs/gpu-rush/baseline.py |
| 剂量 | 20 min（--minutes 20） |
| seed | 1201（固定，可复现） |
| TS eval | gpu-rush crowd seeds 200-223，select-best，每 90 s |
| 后端 | MLX（缺省；fallback 检查） |
| label | gpurush-base20 |

## 目的
探索性基线：探明 gpu-rush 的基线水平（vs 未训练 0.49 pts/round）与可行杠杆。
非假设检验，无 prereg 合同；结果记录于本目录。

## 阻断记录（2026-12-15）：gpu-rush 探针无法运行

发射 gpurush-base20（20 min，seed 1201）即崩溃（exit 1）：
```
opponent 'house:medium': no such house bot for gpu-rush-1v1
(.../dbcli/node_modules/duckbench/baselines/gpu-rush-1v1/house-medium.json); there: none
```

彻查结论：
- gpu-rush-1v1 是真实注册的 duel challenge（GpuRushAdapter，原 Bread Fight，kit 1.10.0）
- 但其 house bots（house:easy/medium/hard）**全系统不存在**：house_bots_root() 回退到
  CLI baselines/（bridge.REPO=None），只有 cliff/egg-run/mamas-brood/seesaw-race/sumo/
  wobbly-raft 六个赛道；gpu-rush-1v1 目录从未打包
- 无 house bot 拉取机制（CLI 只有 `moves fetch` 拉 trained moves，不拉 house bots）
- 4-duck gpu-rush（config 的 EVAL_CHALLENGE）另被 duel.py 拒绝（challenges/__init__.py:112）
- "stand" 对手同样缺失（gpu-rush-1v1/stand.json 不存在）

**判定**：gpu-rush 基线探针被缺失资产阻断，无法按配置运行；不伪造对手（会破坏基线语义）。
Face C 需改道。唯一 config + house bots 齐备的未开发 duel 赛道 = **cliff**（runs 0）。

## 复核注记（2026-12-15 提交 cliff 后）
- 运行时 CLI（sources/dbcli/node_modules/duckbench，cli 0.3.87 / kit 1.31.2）baselines/ 实列
  六赛道：cliff, egg-run, mamas-brood, seesaw-race, sumo, wobbly-raft —— **无 gpu-rush-1v1，
  阻断在运行时安装上二次确认**（非过时副本误判）
- 复活路径（若未来需要）：升级/换 CLI 版本后重查 baselines 是否打包 gpu-rush bots，
  再 `duckbench kit link .` 重链——当前战役不做
