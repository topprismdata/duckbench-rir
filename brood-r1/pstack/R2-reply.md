**BROOD-PSTACK-R2｜机制诊断审查**

**裁决：APPROVE_WITH_CONDITIONS**

仅审查机制归因与证据充分性。以下依据提供的实测摘要，未独立读取原始 episode，不预判后三轮。

## 1. A/B/C 收益归因

| 杠杆 | G4 探索带观测收益 | 证据强度 |
|---|---:|---|
| A：raid 转弯降速 | 38%→44%，+6pp | 较强，摔倒 21→6 |
| B：tow gain2 | 38%→45%，+7pp | 有限，缺直接机制指标 |
| A+B：v15 | 38%→52%，+14pp | 支持组合有效 |
| C：seekraid 0.8 | 52%→64%，+12pp | 探索性，存在择优偏差 |

以上为取整后的观测差值，不是可加总的独立因果贡献。A 的防摔解释最有支撑，但不能将全部改善归于 raid 节点；B 的转向稳定性解释仍待轨迹验证。A+B 未显示明显超加性收益，亦不能据此确认不存在交互。

C 在校验带仍有 27→30 胜（+4.69pp），方向一致、幅度缩小，支持保留收益假设，不足以确认稳定增益。

B′ 仅否定已测 acquire 干预达到预期收益；败局 acquire 耗时较长可能是落后结果，而非失败原因。不能宣告 acquire 瓶颈不存在。

## 2. “偷取换胜率”成立程度

<card gap={3}>
  <caption>G4 探索带 · 同为 64 轮</caption>
  {#each [{n:"胜局",a:33,b:41},{n:"摔倒次数",a:8,b:20},{n:"先摔致败场次",a:1,b:8}] as r}
    <box gap={1}>
      <row align="center">
        **{r.n}**
        <spacer/>
        <text color="secondary" size="sm">{r.a} → {r.b}</text>
      </row>
      <row align="center">
        <caption>v15</caption>
        <box flex={1}><box background="#94a3b8" height={9} radius="sm" width={`${r.a/45*100}%`}/></box>
        <text size="sm" tabularNums>{r.a}</text>
      </row>
      <row align="center">
        <caption>x15</caption>
        <box flex={1}><box background="#3982cb" height={9} radius="sm" width={`${r.b/45*100}%`}/></box>
        <text size="sm" tabularNums>{r.b}</text>
      </row>
    </box>
  {/each}
</card>

成立的是**提前进入 raid，与胜局增加及防摔收益回退同时出现**。尚未成立的是“成功偷取增加导致胜率提高”：0.8m 是行为触发距离，不是 0.2m 的成功偷取条件。

摔倒代价已反映在实际胜率中，无须重复扣分；但门表本身不足以披露机制代价。尤其 x15 的摔倒次数已接近 v13（20 vs 21），不可继续笼统宣称继承 v15 的防摔能力。

另须区分 40 场正常交付胜与 1 场超时胜，60s 不能计作成功 4-home 耗时。

## 3. 最小零训练补诊断

建议利用既有 v15/x15 日志，按 seed × seat 配对，两带分开统计：

- **M1 暴露：** seek→raid 次数、首次进入时间、raid 累计时长。
- **M2 转化：** 成功偷取数、被偷数、净偷取数、偷取后实际交付数。
- **M3 代价：** raid 进入后 1s 内摔倒数及每次进入的摔倒率，区分暴露增加与单位风险增加。
- **M4 配对：** 负转胜、胜转负矩阵，核对净偷取改善是否集中于负转胜局。

事件字段不足则记 `NOT_EVALUABLE`，不得用 raid 停留时间替代成功偷取。

## 4. R2 裁决

**APPROVE_WITH_CONDITIONS。** 保留 A 的防摔解释；B 稳定性机制、C 偷取收益机制均为 OPEN。完成上述日志诊断，或在证据不足时主动降级机制措辞即可；不要求新增模拟、训练或消费 104–135。

本轮认可机制账面的条件性完整性，不构成性能达标或提交授权。

BROOD-PSTACK-R2-DONE