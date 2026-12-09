# SPRINT-PSTACK-R5 五轮终审与 Close-out 裁决

- 会话: https://chatgpt.com/c/6b15f982-8bf0-83ea-8625-69f51b7ce602
- 标记: SPRINT-PSTACK-R5-DONE（命中）
- 抓取时间: 2026-12-07T03:20:57.874Z
- 抓取方式: relay DOM body.innerText 提取（定位末次「ChatGPT said:」与会话尾部 footer 之间；尾部 SPRINT-PSTACK-R5-DONE 命中）
- 裁决: APPROVE_WITH_CONDITIONS（DESIGN_ONLY）— 8 项 close-out 清单 PASS 2 / 有条件 PASS 4 / FAIL 2（D1 重复性 ε 未实测、稳定性门禁未冻结）；体系结构上能区分真实物理提速/种子选择效应/稳定性代价三类效应，但证据闭环未完成；分级解锁合同 E0（零训练补证，已授权）→E1（单变量实验）→E2（训练）→E3（提交）；REVIEW_CYCLE=CLOSED（五轮正式结束）；EVIDENCE_CLOSEOUT=OPEN；M1–M5=OPEN；因果归因=HOLD；ZERO_TRAINING_DIAGNOSTICS=AUTHORIZED；TRAINING=BLOCKED；UPLOAD_QUOTA=CAP_REACHED；SUBMISSION=BLOCKED
- 保真注记: 表格与决策树因 DOM 渲染按原样归档；空白与源可能相差缩进

## Prompt（原文）

【SPRINT-PSTACK-R5】这是 5 个连续审查回合的第 5 轮（末轮），为 close-out 审查：确认实验体系能否可靠区分真实物理提速、种子选择效应与稳定性代价，并给出最终裁决。不碰执行/训练/提交，不选新奖励项。

你的 R4 裁决（APPROVE_WITH_CONDITIONS，DESIGN_REVISION_ONLY）已归档：证据降级获接受（配对 12.14 ms/CI 不含 0/23-32 保留；最快半 9.56 ms 保留描述性、撤销稳健资格）；R3 主体保留；D2 修订为主分析=全 32 配对，D3 修订为增摔倒/稳定性诊断；双主门禁建立（G-A 最快半 ≥20 ms+CI 上界<0；G-B 配对 ≥10 ms+CI 上界<0）；门槛 PROVISIONAL；机制/因果 OPEN；执行/训练/提交 BLOCKED。

请逐项确认以下 8 项 close-out 清单（每项 PASS/有条件 PASS/FAIL+理由）：
1 冻结数据出处/配置哈希/复算脚本（w30 可复现；S-N1 经补充评估重建）。
2 配对 CI 与独立排序 bootstrap 实现（配对 CI 不含 0；最快半 bootstrap CI 上界跨 0）。
3 D1 重复性与最小可辨效应（仍需实测噪声 ε）。
4 冻结摔倒定义/计数单位/稳定性门槛（S-N1 摔倒 20 vs w30 9）。
5 D2/D3 修订及 M1–M5 反证条件。
6 冻结双主门禁与独立确认集（seeds 72–99）。
7 核实完整历史与剩余提交额度（quota NO_UPLOAD/CAP_REACHED）。
8 确认训练授权与提交授权分别审批。

然后给出最终裁决：
- 当前体系（D0–D3 阶梯+双主门禁+独立确认集）能否可靠区分真实物理提速、种子选择效应与稳定性代价？剩余缺口在哪？
- 给出解除执行/训练/提交 BLOCKED 的充分必要条件（需补什么证据、过什么门）。
- 若你认为不足以 close-out，指明最小补充实验集。

不得建议违规姿态或利用判分缺陷；引用按协议（无文献标「经验假设」）；中文，约 700 字。最后独立一行写 SPRINT-PSTACK-R5-DONE。

## Reply（原文）

SPRINT-PSTACK-R5｜五轮终审与 Close-out 裁决

最终裁决：APPROVE_WITH_CONDITIONS（DESIGN_ONLY）

PASS
2/8
有条件 PASS
4/8
FAIL
2/8

实验体系设计

获批

证据闭环

未完成

训练与提交

BLOCKED
1. 八项 Close-out 逐项裁决

#

	

核查项

	

裁决

	

理由




1

	

数据溯源

	

有条件 PASS

	

重建路径合理，尚缺完整配置哈希及脚本冻结凭证




2

	

CI与bootstrap

	

有条件 PASS

	

结果解释正确，尚未独立核验实现




3

	

D1重复性

	

FAIL

	

ε未实测，最小可辨效应未立




4

	

稳定性门禁

	

FAIL

	

摔倒定义、统计单位及容忍阈值未冻结




5

	

D2/D3及M1–M5

	

有条件 PASS

	

设计合理，诊断证据与反证尚未完成




6

	

双主门禁与确认集

	

有条件 PASS

	

结构成立，数值仍属PROVISIONAL，确认集须核实未参与选模




7

	

提交额度

	

PASS

	

按申报状态NO_UPLOAD/CAP_REACHED执行禁止上传；非独立额度审计




8

	

分离授权

	

PASS

	

训练授权不得自动继承为提交授权

2. 实验体系可靠性终判

识别目标

	

设计能力

	

当前证据状态




真实物理提速

	

可检验

	

尚未证实机制




种子选择效应

	

可区分

	

已观察到




稳定性代价

	

可检验

	

已出现警报




机制因果归因

	

有条件可验证

	

OPEN




隐藏种子迁移

	

有限代理验证

	

UNKNOWN

体系具备区分三类效应的结构，但尚不具备可靠执行的完整证据基础。核心缺口是测量重复性、稳定性定义和独立反证。

尤其不能把配对改善12.14 ms解释为已找到可迁移的提速机制。

3. 最小补充实验集（零训练）

工作包

	

内容

	

出口要求




WP1

	

现有64条轨迹与复算脚本审计

	

数据、配置、脚本SHA冻结




WP2

	

8种子×2策略×3次重复

	

48条评估记录，ε可复算




WP3

	

现有64条轨迹摔倒事件普查

	

定义、事件数、受影响种子数、持续时间可复算




WP4

	

D2/D3空间及动力学诊断

	

至少一个机制达到预注册的实验候选条件

WP2可复用符合合同的已有运行；若每个策略每个选定种子已有一次合格记录，只需新增32条。不要求任何梯度更新。

4. 分级解锁合同

权限

	

解除BLOCKED的必要条件（须全部满足）




E0 零训练补证

	

延续R1/R2既有授权




E1 单变量实验执行

	

WP1–WP4通过；D1通过；稳定性门禁冻结；候选机制有证据支持




E2 训练启动

	

E1通过；实验配置、预算、随机种子、停止规则冻结；独立训练授权




E3 官方提交

	

G-A/B/C/M全部通过；独立确认通过；额度确实可用；独立提交授权

上述条件共同满足后，方可解除对应权限阻断。不同层级不得越级授权。

CAP_REACHED期间，即使所有性能门禁通过，官方提交仍为BLOCKED。

5. 五轮最终冻结状态

REVIEW_CYCLE

CLOSED

EXPERIMENT_DESIGN

APPROVED_WITH_CONDITIONS

EVIDENCE_CLOSEOUT

OPEN

M1–M5

OPEN

CAUSAL_ATTRIBUTION

HOLD

ZERO_TRAINING_DIAGNOSTICS

AUTHORIZED

TRAINING

BLOCKED

UPLOAD_QUOTA

CAP_REACHED

SUBMISSION

BLOCKED

本轮未独立核验原始轨迹、脚本及额度记录。所有工程阈值与机制实验处方均属「经验假设」，未引用未经核验的文献。

终审结论：五轮设计评审正式结束，证据闭环尚未结束。不启动训练，不选择新奖励项，不消耗提交额度。若零训练诊断不能支持任何候选机制，则允许以“不训练”结束本次研究，而非强行寻找优化项。 全过程禁止利用违规姿态或判分缺陷。

SPRINT-PSTACK-R5-DONE
