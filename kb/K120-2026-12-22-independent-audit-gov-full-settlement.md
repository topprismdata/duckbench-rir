
## 追记（2026-12-26 晚，LFS 迁移 id 重写映射）

同日为解除 GitHub 100MB 推送上限（owner 裁决转 LFS），对**未推段**（6507784f 之后 84 提交）
做了 git lfs migrate 受限重写：两处 sense-oppvel picture.f32（117.3MB / 53.7MB）改为 LFS 指针，
已推历史 commit id 全部不变。§1 审计执行链与 §2 的 437294bf 引用按以下映射换算（旧 id 在
worktree 与本地对象库中仍可复算）：

| 旧 | 新 |
|---|---|
| 090b1732 | 58c5bf72 |
| f3b4b560 | 9c4ee393 |
| 67cb27cb | 11685fdd |
| 437294bf | 369b9fc5 |
| 9e35afea | ee0a8911 |
| c8861678 | 42defd1c |

本件正文与证据链不受影响（文件字节未动，仅未推段历史 id 漂移）；KB 机器锚同步重锚。
