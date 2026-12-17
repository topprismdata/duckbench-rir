R8-WB-VOID-2

1. Outcome 裁决

CONFIRM / VOID（operator write-off）

故障性质： in-loop TS eval 子进程遭遇 SIGTERM，属于执行基础设施故障，不构成算法失败证据。

实验剂量： 实际运行 61 秒、344,064 steps，仅完成计划时长的 2.54%，不满足完整实验条件。

产物处理： 优雅导出不代表实验有效完成。应保留导出产物、日志及实际预算消耗，但标记为 VOID，不纳入正式性能比较。

2. disposition.summary

CONFIRM / VOID：本次 CPU 训练因执行环境进程组清理导致 in-loop TS eval 子进程异常终止，仅完成 61 秒、344,064 steps，未达到预定实验剂量；保留全部日志、产物及实际预算消耗，不形成算法性能判词，批准采用 --detach 修复进程生命周期管理后重新执行完整训练。

3. 重跑裁决

审查项

	

裁决




本次 attempt 结清为 VOID

	

APPROVE




使用 --detach 隔离进程组

	

APPROVE




算法假设保持不变

	

CONFIRM




按新决策重跑完整 40 min

	

GO

确认 --detach 属于正当的基础设施修复，不改变算法假设。 CPU 替换 MLX 同样不改变研究假设，但后端数值行为及实际训练剂量的等效性仍未建立。

鉴于已经连续两次因基础设施故障中止，建议正式重跑前增加一次低成本 preflight：验证启动调用退出后，训练主进程与 TS eval 子进程均能存活，并至少成功完成一次 in-loop eval。

审阅边界：本裁决依据提交材料，未独立验证进程组故障根因及 --detach 的实际保护效果。

ChatGPT can make mistakes. Check important info.
Latest response




Medium