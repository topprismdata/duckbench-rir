# GPT methods consult R4 - attribution framework for RL-policy improvements

- Channel: omp browser relay -> chatgpt.com (fresh temporary chat)
- Conversation: https://chatgpt.com/c/6b1c9202-2d74-83e9-868a-e41993d6e3b7
- Packet shipped: duck-rl/docs/dg14-gpt-consult-packet-r4-attribution-framework-2026-12-12.md (9682 bytes), attachment verified in the backend (same size)
- Round: 4 of 5 in the DG-14 protocol-review loop, but a methods consult rather than a plan review
- Citation rule handed to the reviewer: resolvable identifiers only (arXiv id / DOI, or github owner/repo + tag/commit); anything not found through search must be labelled UNVERIFIED (from memory); the list is run through scripts/kb/verify_citations.py (DEC:KB-POLICY-01)
- Reply captured via backend-api conversation JSON (assistant message parts on the current_node chain); a second assistant message re-streamed sections 6-final verbatim (byte-identical) and is excluded as a duplicate. An earlier page-DOM capture exists in session history but is superseded by this backend text.
# Round 4 — Independent methods review of the RL-policy attribution framework

**Overall verdict: RETAIN THE FRAMEWORK, REBUILD THE ATTRIBUTION LAYER.**

Your framework is considerably stronger as a system for recording, validating and governing experiments than it is as a system for identifying causal mechanisms.

The most important deficiency is not the choice of PPO, ES, bootstrap estimator or number of evaluation seeds. It is that the framework currently allows evidence about four fundamentally different propositions to be combined into a single conclusion:

- A particular exported policy is faster.
- A particular training intervention produces faster policies.
- A particular physical mechanism explains why those policies are faster.
- That mechanism remains effective under different initial conditions, policies or tasks.

These propositions require different experiments, different experimental units and different standards of evidence. Confirmation of the first does not establish the second, third or fourth.

I would therefore preserve your existing experiment ledger, preregistration discipline, evidence closure validator and confirmation gates, but introduce a formal **attribution hierarchy with non-interchangeable evidence requirements**.

The review below uses your Round 4 attachment as the factual baseline for DuckBench. External literature is used to assess the methodology, not to replace your measured results. Proposed thresholds and experimental designs are explicitly recommendations rather than established findings.

## 1. Assessment of the existing framework

| Existing component | Verdict | Assessment |
|---|---|---|
| Experiment ledger and typed evidence chains | **KEEP** | Strong provenance infrastructure; needs causal evidence typing. |
| Frozen protocols and acceptance gates | **KEEP** | Particularly valuable protection against retrospective endpoint selection. |
| External LLM protocol review | **KEEP WITH LIMITATIONS** | Useful adversarial review, but not independent empirical evidence. |
| Physical mechanism readouts | **UPGRADE** | Currently establish behavioral observations more readily than mechanisms. |
| Same-policy-byte calibration | **UPGRADE** | Correct experimental foundation, insufficient evidence for general agreement. |
| Public competitor trajectory analysis | **RECLASSIFY** | External behavioral references, not causal counterfactuals. |
| Lever map | **UPGRADE** | Must distinguish configuration-specific negative results from general mechanism refutation. |

Your own seven failure modes are coherent: budget confounding, endpoint mismatch, mechanism ambiguity, stability constraints, calibration uncertainty, inadequate causal controls and small-sample inference.

They are not seven independent problems. Most originate from three missing structural elements:

<box border radius="lg" padding={3} gap={3}>
  <row align="center">
    <box background="surface-secondary" radius="md" size="44px" align="center" justify="center"><icon name="git-branch" size="xl"/></box>
    <box flex={1} gap=1>
      **A. Causal identification**

      <text size="sm">What intervention changed, compared with which counterfactual, at what fixed budget?</text>
    </box>
  </row>
  <divider/>
  <row align="center">
    <box background="surface-secondary" radius="md" size="44px" align="center" justify="center"><icon name="target" size="xl"/></box>
    <box flex={1} gap=1>
      **B. Estimand alignment**

      <text size="sm">What quantity is being optimized, confirmed, measured and ultimately claimed?</text>
    </box>
  </row>
  <divider/>
  <row align="center">
    <box background="surface-secondary" radius="md" size="44px" align="center" justify="center"><icon name="chart-no-axes-combined" size="xl"/></box>
    <box flex={1} gap=1>
      **C. Uncertainty decomposition**

      <text size="sm">Which uncertainty comes from training, evaluation seeds, candidate selection or the evaluator itself?</text>
    </box>
  </row>
</box>

The distinction matters because adding more evaluation seeds cannot repair a confounded training experiment, and adding more ledger records cannot establish a causal mechanism that was never experimentally isolated.

## 2. Literature and GitHub research

I searched across empirical RL methodology, causal attribution, stochastic simulation, order statistics, reward hacking, constrained RL, robotic locomotion and evolutionary policy search.

The closest existing work is distributed across several disciplines. I did not find a single verified publication that combines all of your requirements: stochastic policy training, finite-panel leaderboard scoring, physical mechanism attribution, stability constraints and a machine-validated claim-evidence ledger.

### 2.1 Empirical RL methodology and causal attribution

| ID | Search-verified publication | Relevance to your framework |
|---|---|---|
| P01 | Henderson et al., **Deep Reinforcement Learning that Matters**. AAAI, 2018. [arXiv:1709.06560](https://arxiv.org/abs/1709.06560) <Cite ref="turn287367academia75"/> | Random seeds, implementation differences and hyperparameters can undermine attribution. Problems 1, 6, 7. |
| P02 | Agarwal et al., **Deep Reinforcement Learning at the Edge of the Statistical Precipice**. NeurIPS, 2021. [arXiv:2108.13264](https://arxiv.org/abs/2108.13264) <Cite ref="turn546252view0"/> | Interval estimates, performance distributions and uncertainty with few independent training runs. Problems 2, 7. |
| P03 | Colas et al., **How Many Random Seeds? Statistical Power Analysis in Deep Reinforcement Learning Experiments**. arXiv, 2018. [arXiv:1806.08295](https://arxiv.org/abs/1806.08295) <Cite ref="turn287367academia76"/> | Prospective power analysis and training-seed requirements. Problems 6, 7. |
| P04 | Patterson et al., **Empirical Design in Reinforcement Learning**. JMLR, 2024. [arXiv:2304.01315](https://arxiv.org/abs/2304.01315) <Cite refs={["turn287367search3","turn429994academia38"]}/> | General experimental methodology for RL research. The closest overarching methodological reference for your framework. |
| P05 | Engstrom et al., **Implementation Matters in Deep Policy Gradients: A Case Study on PPO and TRPO**. ICLR, 2020. [arXiv:2005.12729](https://arxiv.org/abs/2005.12729) <Cite ref="turn429994academia40"/> | Demonstrates how supposedly auxiliary implementation choices complicate attribution of performance gains. Problems 1, 6. |
| P06 | Andrychowicz et al., **What Matters In On-Policy Reinforcement Learning? A Large-Scale Empirical Study**. ICLR, 2021. [arXiv:2006.05990](https://arxiv.org/abs/2006.05990) <Cite ref="turn927412academia28"/> | Controlled investigation of more than 50 implementation and algorithmic choices. Problems 1, 6. |
| P07 | Glasserman and Yao, **Some Guidelines and Guarantees for Common Random Numbers**. Management Science, 1992. [DOI:10.1287/mnsc.38.6.884](https://doi.org/10.1287/mnsc.38.6.884) <Cite ref="turn546252search5"/> | Principled use of shared randomness in stochastic comparisons, including when it reduces variance. Problems 6, 7. |
| P08 | Imai et al., **A General Approach to Causal Mediation Analysis**. Psychological Methods, 2010. [DOI:10.1037/a0020761](https://doi.org/10.1037/a0020761) <Cite ref="turn546252search0"/> | Separates total treatment effects from effects transmitted through proposed mechanisms. Problem 3. |

**Most important finding:** P05 and P06 directly support the concern raised by your r48 → DG-11R comparison. A better-performing configuration is not evidence that one changed component accounts for its improvement.

P08 adds a further distinction that your framework is missing: even a properly randomized reward intervention does not automatically identify which intermediate behavioral variable mediates its performance effect.

### 2.2 Reward shaping, physical mechanisms and stability

| ID | Search-verified publication | Relevance |
|---|---|---|
| P09 | Skalse et al., **Defining and Characterizing Reward Hacking**. NeurIPS, 2022. [arXiv:2209.13085](https://arxiv.org/abs/2209.13085) <Cite ref="turn429994academia39"/> | Formal distinction between improvement in a proxy objective and improvement in the intended objective. Problem 3. |
| P10 | Mysore et al., **Regularizing Action Policies for Smooth Control with Reinforcement Learning**. ICRA, 2021. [arXiv:2012.06644](https://arxiv.org/abs/2012.06644) <Cite refs={["turn303804academia63","turn303804search0"]}/> | Particularly relevant to your action-rate smoothness intervention. Examines learned control-signal smoothness and high-frequency behavior. Problems 3, 4. |
| P11 | Siekmann et al., **Sim-to-Real Learning of All Common Bipedal Gaits via Periodic Reward Composition**. ICRA, 2021. [arXiv:2011.01387](https://arxiv.org/abs/2011.01387) <Cite ref="turn668861academia43"/> | Physically interpretable gait specifications using periodic behavior. Useful for mechanism readout design. Problem 3. |
| P12 | Achiam et al., **Constrained Policy Optimization**. ICML, 2017. [arXiv:1705.10528](https://arxiv.org/abs/1705.10528) <Cite refs={["turn287367academia74","turn287367search1"]}/> | Separates reward optimization from explicit safety constraints, including simulated locomotion. Problem 4. |
| P13 | Zhang et al., **CVaR-Constrained Policy Optimization for Safe Reinforcement Learning**. IEEE Transactions on Neural Networks and Learning Systems, 2025. [DOI:10.1109/TNNLS.2023.3331304](https://doi.org/10.1109/TNNLS.2023.3331304) <Cite ref="turn287367search2"/> | Tail-risk constraints rather than merely expected safety costs. Problem 4. |
| P14 | Peng et al., **Sim-to-Real Transfer of Robotic Control with Dynamics Randomization**. ICRA, 2018. [arXiv:1710.06537](https://arxiv.org/abs/1710.06537) <Cite ref="turn429994academia41"/> | Testing policy robustness under changes in physical dynamics. Problems 3, 5. |
| P15 | Muratore et al., **Assessing Transferability from Simulation to Reality for Reinforcement Learning**. IEEE Transactions on Pattern Analysis and Machine Intelligence, 2021. [arXiv:1907.04685](https://arxiv.org/abs/1907.04685) <Cite ref="turn429994search28"/> | Simulation optimization bias: optimizing against an imperfect simulator can exploit its modeling errors. Problem 5. |
| P16 | **Safe Reinforcement Learning for Legged Locomotion**. arXiv, 2022. [arXiv:2203.02638](https://arxiv.org/abs/2203.02638) <Cite ref="turn453582academia7"/> | Explicit safety and recovery interventions for learned locomotion. Problem 4. |

P10 is the most directly relevant publication to your current physical hypothesis. However, its findings do **not** establish that halving your particular smoothness penalty increases cadence or explains your 38 ms improvement. That remains a DuckBench-specific experimental question.

### 2.3 Evaluation statistics, calibration and holdout validity

| ID | Search-verified publication | Relevance |
|---|---|---|
| P17 | Hoeffding, **A Class of Statistics with Asymptotically Normal Distribution**. Annals of Mathematical Statistics, 1948. [DOI:10.1214/aoms/1177730196](https://doi.org/10.1214/aoms/1177730196) <Cite ref="turn546252search15"/> | U-statistics: mathematical foundation for estimating expected best-12-of-24 scores from a larger seed population. Problems 2, 5, 7. |
| P18 | Bland and Altman, **Measuring Agreement in Method Comparison Studies**. Statistical Methods in Medical Research, 1999. [DOI:10.1177/096228029900800204](https://doi.org/10.1177/096228029900800204) <Cite ref="turn303804search1"/> | Measurement agreement, repeated observations and limits of agreement. Problem 5. |
| P19 | Lakens, **Equivalence Tests: A Practical Primer for t Tests, Correlations, and Meta-Analyses**. Social Psychological and Personality Science, 2017. [DOI:10.1177/1948550617697177](https://doi.org/10.1177/1948550617697177) <Cite ref="turn303804search5"/> | Establishing practical equivalence rather than interpreting nonsignificance as equality. Problems 5, 7. |
| P20 | Dwork et al., **Generalization in Adaptive Data Analysis and Holdout Reuse**. NeurIPS, 2015. [arXiv:1506.02629](https://arxiv.org/abs/1506.02629) <Cite ref="turn546252academia100"/> | The statistical consequences of repeatedly consulting evaluation data during adaptive development. Problems 2, 7. |

P17 is potentially the highest-value mathematical addition to your evaluation engine. It provides a way to target the actual finite-panel competition statistic rather than approximate it with a different quantile or median.

The exact best-12-of-24 estimator proposed in Section 4 is my derivation from that statistical framework, not a claim that Hoeffding studied DuckBench or its exact scoring rule.

### 2.4 Evolutionary policy search

| ID | Search-verified publication | Relevance |
|---|---|---|
| P21 | Salimans et al., **Evolution Strategies as a Scalable Alternative to Reinforcement Learning**. arXiv, 2017. [arXiv:1703.03864](https://arxiv.org/abs/1703.03864) <Cite ref="turn287367academia73"/> | High-dimensional black-box policy optimization, mirrored perturbations and scalable ES. |
| P22 | Hansen, **The CMA Evolution Strategy: A Tutorial**. arXiv, 2016. [arXiv:1604.00772](https://arxiv.org/abs/1604.00772) <Cite ref="turn927412academia30"/> | Mutation scale, covariance adaptation and evolutionary search design. |
| P23 | Such et al., **Deep Neuroevolution: Genetic Algorithms Are a Competitive Alternative for Training Deep Neural Networks for Reinforcement Learning**. arXiv, 2017. [arXiv:1712.06567](https://arxiv.org/abs/1712.06567) <Cite ref="turn927412academia31"/> | Evidence that population-based gradient-free optimization can work for large neural policies, including locomotion. |

These support the legitimacy of your 1,806-parameter last-layer search. They do not establish that last-layer ES is optimal for DuckBench, nor that an ES-discovered improvement identifies its physical mechanism.

### 2.5 GitHub — version-pinned repositories

The following are identifiable repository revisions retrieved through GitHub search, release pages or the GitHub connector. I deliberately provide pinned versions rather than floating `main` or `master` branches.

<box gap={3}>
  <row align="start">
    <icon name="github" size="xl"/>
    <box flex={1} gap={1}>
      **G01 — rliable**

      `google-research/rliable`

      <text size="xs" preserveWhitespace={true}>3ccd9f4dea577a04d3d2b557f259aac08badbd81</text>

      [Pinned commit](https://github.com/google-research/rliable/commit/3ccd9f4dea577a04d3d2b557f259aac08badbd81)

      Statistical evaluation, bootstrap intervals, performance profiles and robust aggregate metrics. Problems 2 and 7. Use as a reference, not as an unchanged implementation of your hierarchical best-K statistic. <Cite ref="turn429994search10"/>
    </box>
  </row>
  <divider/>
  <row align="start">
    <icon name="github" size="xl"/>
    <box flex={1} gap={1}>
      **G02 — CleanRL**

      `vwxyzjn/cleanrl@v0.5.0`

      [Pinned release](https://github.com/vwxyzjn/cleanrl/releases/tag/v0.5.0)

      Transparent single-file RL implementations and experiment instrumentation. Useful for auditing hidden implementation differences and constructing reproducible ablations. Problems 1 and 6. <Cite refs={["turn429994search3","turn303804view2"]}/>
    </box>
  </row>
  <divider/>
  <row align="start">
    <icon name="github" size="xl"/>
    <box flex={1} gap={1}>
      **G03 — RL Baselines3 Zoo**

      `DLR-RM/rl-baselines3-zoo@v2.4.0`

      [Pinned release](https://github.com/DLR-RM/rl-baselines3-zoo/releases/tag/v2.4.0)

      Reference harness for training, evaluating and comparing RL configurations. Problems 1 and 6. <Cite ref="turn927412view1"/>
    </box>
  </row>
  <divider/>
  <row align="start">
    <icon name="github" size="xl"/>
    <box flex={1} gap={1}>
      **G04 — evosax**

      `RobertTLange/evosax@v.0.2.0`

      [Pinned release](https://github.com/RobertTLange/evosax/releases/tag/v.0.2.0)

      Evolution strategy implementation reference. Useful for studying ask/tell interfaces, population generation and optimizer separation from the evaluator. Problems 2 and 4. <Cite refs={["turn429994search8","turn927412view2"]}/>
    </box>
  </row>
  <divider/>
  <row align="start">
    <icon name="github" size="xl"/>
    <box flex={1} gap={1}>
      **G05 — pycma**

      `CMA-ES/pycma@r3.0.3`

      [Pinned release](https://github.com/CMA-ES/pycma/releases/tag/r3.0.3)

      Reference CMA-ES implementation. Useful for mutation-scale and population-search comparisons, not evidence that CMA-ES will outperform your existing search. <Cite ref="turn668861view3"/>
    </box>
  </row>
  <divider/>
  <row align="start">
    <icon name="github" size="xl"/>
    <box flex={1} gap={1}>
      **G06 — MLflow**

      `mlflow/mlflow@v2.19.0`

      [Pinned release](https://github.com/mlflow/mlflow/releases/tag/v2.19.0)

      Experiment parameters, runs, metrics and artifact management. Useful infrastructure, but does not replace your causal claim validator. <Cite ref="turn668861view1"/>
    </box>
  </row>
  <divider/>
  <row align="start">
    <icon name="github" size="xl"/>
    <box flex={1} gap={1}>
      **G07 — PROV**

      `trungdong/prov`

      <text size="xs" preserveWhitespace={true}>473349619e4ab524ace3233a043551f9c27b411b</text>

      [Pinned commit](https://github.com/trungdong/prov/commit/473349619e4ab524ace3233a043551f9c27b411b)

      W3C provenance data-model implementation, useful for interoperable representation of entities, activities and derivation relationships. Particularly relevant to your EXP/RUN/EV/RES graph. <Cite refs={["turn668861search4","turn453582view1"]}/>
    </box>
  </row>
</box>

**Repository recommendation:** do not migrate your ledger to MLflow, PROV or another experiment tracker. Your CLM/CEX semantics, supersession rules and evidence closure requirements serve a different purpose. Borrow interoperability conventions and implementation patterns while retaining your own scientific claim model.

All 23 publications and seven repository revisions above have search-retrieved identifiers. I have not executed the repositories or run your citation checker. The pinned versions are reproducible reference points, not recommendations to install those particular versions. No memory-only citation is included.

---

## 3. The improved framework: five levels of attribution

I recommend introducing an explicit attribution level into every `CLM` and `CEX` record.

The governing principle is that **evidence at one level must never automatically authorize a claim at a higher level.**

<box border radius="lg" padding={3} gap={2}>
  {#each [
    ["A4","Transferable mechanism","Replicated across independent checkpoints, environments or tasks."],
    ["A3","Causal physical mechanism","Targeted intervention, mechanism suppression and rescue tests."],
    ["A2","Causal training-intervention effect","Matched-budget, independently replicated training experiments."],
    ["A1","Reproducible policy improvement","Frozen policy bytes, independent seeds, correct endpoint."],
    ["A0","Observed performance","Recorded score, trajectory or leaderboard receipt."]
  ] as item,i}
    <row align="center" gap={3}>
      <box width="42px" height="42px" background={i===4?"#64748b":i===3?"#2563eb":i===2?"#0f766e":i===1?"#7c3aed":"#475569"} radius="md" align="center" justify="center">
        <text color="#ffffff" weight="medium">{item[0]}</text>
      </box>
      <box flex={1} gap=1>
        **{item[1]}**
        <caption>{item[2]}</caption>
      </box>
    </row>
    {#if i!==4}
      <row gap={3}>
        <box width="42px" align="center"><icon name="arrow-up" color="secondary"/></box>
        <caption>Requires additional experimental evidence</caption>
      </row>
    {/if}
  {/each}
</box>

| Level | Permitted claim | Experimental unit |
|---|---|---|
| A0 | Policy B recorded 2.233 s | Official attempt |
| A1 | Policy B outperforms frozen policy A under the specified evaluation distribution | Evaluation seed or panel |
| A2 | Reducing the smoothness coefficient improves expected policy performance at fixed training budget | Independent training block |
| A3 | Increased gait cadence mediates part of the improvement | Controlled mechanism intervention |
| A4 | The identified mechanism generalizes to a defined class of locomotion problems | Independent checkpoints, environments or tasks |

### Provisional classification of your current evidence

| Existing conclusion | Supported level |
|---|---|
| Official receipt of 2.233 s | A0 — ESTABLISHED |
| Local performance advantage of the exported candidate | A1 — subject to the corrected confirmation gate |
| Halving the smoothness brake caused −38 ms | A2 — NOT IDENTIFIED |
| Higher cadence explains the improvement | A3 — MECHANISM HYPOTHESIS |
| The reward defines the boundary of a local optimization basin | A3 — NOT ESTABLISHED |
| General usefulness of the intervention for legged locomotion | A4 — NOT TESTED |

This is a classification of the evidence described in your attachment, not an independent reproduction of the underlying experiments.

The benefit is that your competitive achievement remains valid even when causal attribution fails. You do not need to weaken an established A0 or A1 result merely because its explanation remains uncertain.

---

## 4. Resolution of the seven failure modes

### 4.1 Failure mode 1 — Budget confounding

**Verdict: the existing comparison is non-identifying. Introduce matched-budget branching as a mandatory control.**

Your observed comparison changes two variables:

<card gap={3}>
  <grid columns={2} gap={2}>
    <grid-item>
      <box gap={1}>
        <caption>r48</caption>
        <title size="2xl" tabularNums={true}>29.2 M</title>
        <caption>Training steps</caption>
        <text size="sm">Smoothness: 0.10</text>
        <text size="sm">30.3 minutes</text>
      </box>
    </grid-item>
    <grid-item>
      <box gap={1}>
        <caption>DG-11R</caption>
        <title size="2xl" tabularNums={true}>59.4 M</title>
        <caption>Training steps</caption>
        <text size="sm">Smoothness: 0.05</text>
        <text size="sm">60.4 minutes</text>
      </box>
    </grid-item>
  </grid>
  <divider/>
  <row align="center">
    <box flex={1}>
      <caption>Observed combined improvement</caption>
      <title size="2xl" color="success">−38 ms</title>
    </box>
    <box flex={1}>
      <caption>Identified intervention effect</caption>
      <title size="xl">Unknown</title>
    </box>
  </row>
</card>

The literature in P01, P04, P05 and P06 supports controlling implementation and experimental conditions. Your concrete solution should be a blocked factorial experiment.

<card gap={2}>
  <title>Matched 2 × 2 experiment</title>
  <caption>Every cell begins from the same frozen parent within each training-seed block.</caption>
  <svg viewBox="0 0 340 226" width="100%">
    <text x="205" y="17" fontSize="11" fill="currentColor" textAnchor="middle">Continuation budget</text>
    <text x="148" y="37" fontSize="11" fill="currentColor" textAnchor="middle">29.2 M steps</text>
    <text x="267" y="37" fontSize="11" fill="currentColor" textAnchor="middle">59.4 M steps</text>
    <text x="7" y="76" fontSize="12" fontWeight="600" fill="currentColor">λ = 0.10</text>
    <text x="7" y="90" fontSize="9" fill="currentColor">Control</text>
    <text x="7" y="151" fontSize="12" fontWeight="600" fill="currentColor">λ = 0.05</text>
    <text x="7" y="165" fontSize="9" fill="currentColor">Treatment</text>
    {#each [{x:98,y:46,l:"A",t:"Short control",c:"#64748b"},{x:217,y:46,l:"B",t:"Long control",c:"#64748b"},{x:98,y:121,l:"C",t:"Short treatment",c:"#0d9488"},{x:217,y:121,l:"D",t:"Long treatment",c:"#0d9488"}] as cell}
      <rect x={cell.x} y={cell.y} width="100" height="58" rx="5" fill={cell.c} opacity=".12" stroke={cell.c}/>
      <text x={cell.x+50} y={cell.y+23} textAnchor="middle" fontSize="17" fontWeight="600" fill={cell.c}>{cell.l}</text>
      <text x={cell.x+50} y={cell.y+41} textAnchor="middle" fontSize="10" fill="currentColor">{cell.t}</text>
    {/each}
    <path d="M198 75 H217 M198 150 H217 M148 104 V121 M267 104 V121" stroke="currentColor" strokeWidth="1.5" strokeDasharray="3 3" opacity=".6"/>
    <text x="207" y="200" fontSize="10" textAnchor="middle" fill="currentColor">Horizontal: budget effect</text>
    <text x="207" y="215" fontSize="10" textAnchor="middle" fill="currentColor">Vertical: smoothness intervention effect</text>
  </svg>
</card>

The estimable contrasts become:

| Contrast | Interpretation |
|---|---|
| B − A | Additional training under the original recipe |
| C − A | Smoothness intervention at short budget |
| D − B | Smoothness intervention at long budget |
| D − C | Additional training under the modified recipe |
| (D − B) − (C − A) | Intervention × budget interaction |

If both budget observations can be collected as predetermined checkpoints from uninterrupted training, this design requires only **two long training runs per seed block**, rather than four separate runs.

However, this shortcut is valid only if the intended training schedule does not depend on the configured total budget. For example, a learning-rate schedule parameterized by total training steps could invalidate the short checkpoint as a substitute for a genuinely short-budget run.

**Mandatory control fields:**

- Parent checkpoint, optimizer state and normalization state.
- Training steps, gradient updates and elapsed wall-clock time.
- Randomness manifest and environment configuration.
- Exact intervention diff.
- Checkpoint selection rule.

Fix the primary budget in environment steps or another explicitly justified unit. Report wall-clock cost separately.

The causal statement should be restricted to the designated budget, parent checkpoint and training-seed population. Single-variable intervention design does not require that only one downstream behavioral variable changes.

---

### 4.2 Failure mode 2 — Three different objectives in one chain

**Verdict: adopt one primary estimand, with explicitly subordinate search surrogates and diagnostic endpoints.**

Your three statistics are not interchangeable.

For a lower-is-better time distribution \(F_\pi\), define the official scoring functional:

\[
h(t_1,\ldots,t_{24})
=\frac{1}{12}\sum_{j=1}^{12}t_{(j)}
\]

where the ordered times include the frozen 30 s DNF convention.

The primary local target should be:

\[
J(\pi)=
\mathbb E_{S\sim P^{24}}[h(T_\pi(S))]
\]

assuming independent evaluation seeds from a specified distribution \(P\). If the board uses stratified or dependent seed panels, replace \(P^{24}\) with that panel-generating design.

The target is **the expected score of a fresh 24-seed official-shaped panel**, not the fastest half of an arbitrarily large evaluation population.

#### Why the three objectives disagree

Consider a deliberately simplified example using 24 seeds.

<card gap={3}>
  <grid columns={2}>
    <grid-item>
      <box gap={1}>
        **Baseline A**
        <caption>12 seeds at 2.20 s</caption>
        <caption>12 seeds at 2.40 s</caption>
        <title size="2xl">2.20 s</title>
        <caption>Board score</caption>
      </box>
    </grid-item>
    <grid-item>
      <box gap={1}>
        **Candidate B**
        <caption>24 seeds at 2.21 s</caption>
        <caption>Same paired seeds</caption>
        <title size="2xl" color="danger">2.21 s</title>
        <caption>Board score</caption>
      </box>
    </grid-item>
  </grid>
  <divider/>
  <row>
    <box flex={1}>
      <caption>Median paired change</caption>
      <title size="xl" color="success">−90 ms</title>
    </box>
    <box flex={1}>
      <caption>Official-shaped change</caption>
      <title size="xl" color="danger">+10 ms</title>
    </box>
  </row>
</card>

Both conclusions are mathematically correct. The candidate improves typical performance while worsening competition performance.

#### Proposed hierarchy

| Stage | Endpoint | Authority |
|---|---|---|
| Training | Differentiable reward or policy objective | Optimization surrogate |
| Development search | Estimated expected best-12-of-24 on 32 seeds | Candidate selection only |
| Confirmation | Paired change in expected best-12-of-24 on 384 fresh seeds | Primary scientific performance endpoint |
| Official attempt | Actual server score and validity decision | Competition result |
| Diagnostics | Median time, mean time, cadence, falls, upper-tail time | Secondary explanatory endpoints |

A surrogate is permitted to differ from the primary estimand for computational reasons. It must not silently replace it.

#### Important mathematical improvement: an exact finite-panel estimator

Your development band of 32 seeds and confirmation band of 384 seeds can use **the same 24-seed scoring functional**.

For \(m\) available evaluation seeds, where \(m\ge24\), define:

\[
\widehat J_m(\pi)=
\frac{1}{\binom m{24}}
\sum_{\substack{I\subseteq\{1,\ldots,m\}\\|I|=24}}
h(T_\pi(I))
\]

This is a U-statistic of order 24, based on the statistical construction in P17.

Under independent, identically distributed sampling from the target seed distribution, it is an unbiased estimator of the expected finite-panel score for a fixed policy.

The obvious objection is computational cost. But **you do not need to enumerate the subsets**.

Sort the available times into \(t_{(1)},\ldots,t_{(m)}\). Then:

\[
\widehat J_m=\sum_{i=1}^{m}w_i t_{(i)}
\]

with exact combinatorial weights

\[
w_i=
\frac{
\displaystyle\sum_{j=0}^{11}
\binom{i-1}{j}\binom{m-i}{23-j}
}{
12\binom m{24}
}
\]

using the convention that impossible binomial coefficients equal zero.

The numerator counts subsets in which observation \(i\) belongs to the fastest 12.

<card gap={3}>
  <title>How the scoring estimators weight evaluation runs</title>
  <caption>Illustration using 32 available seed results, ordered fastest to slowest.</caption>
  <svg viewBox="0 0 340 228" width="100%">
    {#each [{y:15,label:"Best 12 of all 32 (wrong target)",color:"#dc2626",k:12},{y:84,label:"Best 16 of 32 (approximation)",color:"#d97706",k:16},{y:153,label:"Exact expected best 12 of 24",color:"#0d9488",k:0}] as band}
      <text x="12" y={band.y+10} fontSize="11" fontWeight="500" fill="currentColor">{band.label}</text>
      <line x1="12" x2="328" y1={band.y+50} y2={band.y+50} stroke="currentColor" opacity=".2"/>
      {#each Array.from({length:32},(_,i)=>i) as i}
        <rect x={12+i*9.9} y={band.y+50-(band.k===0?(i<8?28:i<13?28-(i-8)*1.2:i===13?21:i===14?16:i===15?10:i===16?5:i===17?2:i===18?.6:0):(i<band.k?28:0))} width="7.7" height={band.k===0?(i<8?28:i<13?28-(i-8)*1.2:i===13?21:i===14?16:i===15?10:i===16?5:i===17?2:i===18?.6:0):(i<band.k?28:0)} fill={band.color} rx="1"/>
      {/each}
    {/each}
    <text x="12" y="225" fontSize="9" fill="currentColor">Fastest</text>
    <text x="328" y="225" fontSize="9" textAnchor="end" fill="currentColor">Slowest</text>
  </svg>
  <caption>Conceptual weight profiles; the exact implementation must use the combinatorial formula, not the illustrated heights.</caption>
</card>

A reference implementation of the point estimator is short:

<CodeBlock language="python" editable>
from math import comb

def panel_weights(m, n=24, k=12):
    if not (1 <= k <= n <= m):
        raise ValueError("Require 1 <= k <= n <= m")

    denominator = k * comb(m, n)

    def C(a, b):
        return comb(a, b) if 0 <= b <= a else 0

    return [
        sum(
            C(i, j) * C(m - i - 1, n - 1 - j)
            for j in range(k)
        ) / denominator
        for i in range(m)
    ]

def expected_board_score(times, n=24, k=12):
    weights = panel_weights(len(times), n, k)
    return sum(w * t for w, t in zip(weights, sorted(times)))
</CodeBlock>

This proposal uses every available evaluation seed and eliminates the finite-panel objective mismatch between development and confirmation.

Before deployment, test it against exhaustive enumeration on small synthetic cases, Monte Carlo panel sampling, ties, all-DNF cases and the actual 30 s DNF encoding.

**Boundary:** it cannot remove adaptive overfitting to the fixed 32 development seeds. It aligns the statistic, not the sampling distribution. Nor does it prove that your local seed distribution matches the hidden board population.

---

### 4.3 Failure mode 3 — Mechanism versus objective artifact

**Verdict: your current physical readouts support a mechanistic hypothesis, but not yet a causal mechanism.**

The smoothness intervention raises a plausible physical explanation:

<box border radius="lg" padding={2}>
  <svg viewBox="0 0 340 266" width="100%">
    <defs>
      <marker id="arrA3" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="#64748b"/></marker>
    </defs>
    {#each [{x:94,y:7,w:152,h:40,a:"Smoothness penalty",b:"0.10 → 0.05",c:"#2563eb"},{x:94,y:65,w:152,h:40,a:"Learned policy changes",b:"Control-signal dynamics",c:"#64748b"},{x:6,y:132,w:155,h:43,a:"Higher gait cadence",b:"Proposed mediator",c:"#0d9488"},{x:179,y:132,w:155,h:43,a:"Reduced stability",b:"Possible side effect",c:"#dc2626"},{x:6,y:218,w:155,h:40,a:"Faster sprint",b:"Intended outcome",c:"#0d9488"},{x:179,y:218,w:155,h:40,a:"Falls / invalidity",b:"Adverse outcome",c:"#dc2626"}] as node}
      <rect x={node.x} y={node.y} width={node.w} height={node.h} rx="6" fill={node.c} fillOpacity=".10" stroke={node.c} strokeOpacity=".7"/>
      <text x={node.x+node.w/2} y={node.y+17} fontSize="11" fontWeight="600" textAnchor="middle" fill={node.c}>{node.a}</text>
      <text x={node.x+node.w/2} y={node.y+31} fontSize="10" textAnchor="middle" fill="currentColor">{node.b}</text>
    {/each}
    <g stroke="#64748b" strokeWidth="1.4" fill="none" markerEnd="url(#arrA3)">
      <path d="M170 47 V65"/>
      <path d="M170 105 V116 H84 V132"/>
      <path d="M170 105 V116 H256 V132"/>
      <path d="M84 175 V218" strokeDasharray="4 3"/>
      <path d="M256 175 V218" strokeDasharray="4 3"/>
      <path d="M100 175 Q115 197 180 232" strokeDasharray="4 3"/>
    </g>
    <text x="170" y="207" fontSize="9" fill="currentColor" textAnchor="middle">Unisolated causal paths</text>
  </svg>
  <caption>Working causal model, not an established causal graph. Other policy changes and confounding pathways remain possible.</caption>
</box>

#### The central problem with cadence as evidence

If gait cycle count is unchanged and frequency is calculated as cycles divided by sprint time,

\[
f=\frac{N_{\mathrm{cycles}}}{T}
\]

then higher cadence follows mechanically from lower time.

It may be a useful decomposition of performance, but it cannot serve as independent proof of why performance improved.

Your trunk-attitude fundamental-frequency measurement could provide more independent evidence, provided it is independently estimated from the signal, validated against contact cycles, and not merely another representation of the same time measurement.

The distinction is crucial:

- **Kinematic explanation:** the robot traversed the same distance in fewer seconds with approximately the same number of cycles.
- **Causal explanation:** independently manipulating cadence changes sprint time in the predicted direction while alternative pathways are controlled.

You currently have stronger evidence for the former.

#### Proposed physical readout contract

Drawing on P10, P11 and P14, I recommend five families of mechanism readouts.

| Family | Registered measurements | Purpose |
|---|---|---|
| Gait structure | Foot-contact cycle frequency, stride displacement, duty factor, phase relationships | Determine whether the robot actually changes gait cadence or gait family |
| Propulsion | Forward velocity, acceleration, horizontal contact impulse, slip | Identify where forward motion improves |
| Actuation | Action-rate RMS, action spectrum, torque saturation, mechanical power | Measure the direct effect associated with smoothness regularization |
| Stability | Trunk angular velocity, orientation excursions, body-height violations, time to first fall | Determine the cost of increased speed |
| Robustness | Response to controlled disturbances, initial-state variations and dynamics perturbations | Test whether the mechanism survives outside its nominal trajectory |

All readouts should be calculated in predeclared event-aligned windows. For example, start-to-line, first gait cycle, sustained gait and post-finish recovery must not be pooled without justification.

For short sprint recordings, also report the uncertainty of the frequency estimate. A conventional FFT on a roughly two-second record has coarse native frequency-bin spacing; finer parametric or contact-event estimates may be possible, but require validation.

#### A3 mechanism identification experiment

Once A2 is established, conduct the following controlled tests on frozen policies.

| Test | Intervention | Expected result if hypothesis is correct |
|---|---|---|
| M1 — Replication | Matched-budget smoothness intervention across training seeds | Contact-derived cadence increases consistently |
| M2 — Dose response | Several predeclared smoothness coefficients | Predictable behavioral response within a defined operating range |
| M3 — Suppression | Validated intervention reducing the candidate's cadence toward baseline | Part of the speed advantage disappears |
| M4 — Rescue | Independently restore the hypothesized behavior | The speed advantage partly returns |
| M5 — Alternative explanation | Measure stride displacement, impulse, slip and actuation changes | Competing mechanisms cannot fully explain the result |
| M6 — Negative control | Mechanism-irrelevant or sham intervention | No comparable systematic effect |

The critical requirement is intervention specificity. Simply low-pass filtering actions, for example, might simultaneously change cadence, torque, balance and feedback delay. That would be evidence about a compound controller intervention, not isolated causal mediation.

If cadence cannot be manipulated without substantial changes to those other variables, retain the classification `MECHANISM_SUPPORTED_BUT_NOT_ISOLATED`.

#### Is this reward hacking?

Not necessarily.

P09 distinguishes proxy improvement from true-objective improvement. Your faster policy with more falls could represent:

| Interpretation | Required evidence |
|---|---|
| Legitimate speed–stability trade-off | Speed improves while intended safety constraints remain satisfied |
| Specification exploitation | Score improves by taking advantage of an omission in the intended validity or safety objective |
| Simulator exploitation | Improvement depends on erroneous or unrealistic simulation behavior |
| Physical mechanism | A controlled behavioral pathway produces the improvement |

These interpretations are not mutually exclusive. A genuine physical speed mechanism can coexist with a poorly specified safety objective.

---

### 4.4 Failure mode 4 — Stability is not in the objective

**Verdict: retain the hard final feasibility requirement, but stop using a binary pass/fail result as the only information available to the search optimizer.**

Your baseline completes only 10 of 32 development seeds without a fall, and the feasibility filter rejects 12–18 of 32 candidates per generation. This creates both a sample-noise problem and an optimization-information problem.

The solution is to separate **search guidance from acceptance authority**.

Formulate the ultimate problem as:

\[
\begin{aligned}
\min_\theta\quad &J(\pi_\theta)\\
\text{subject to}\quad
&p_{\mathrm{invalid}}(\pi_\theta)\le\epsilon_v\\
&p_{\mathrm{preFall}}(\pi_\theta)
-p_{\mathrm{preFall}}(\pi_0)\le\delta_f\\
&\operatorname{CVaR}_{\alpha}(C_\theta)\le c_{\max}
\end{aligned}
\]

where the final constraint is optional and \(C_\theta\) is a specifically defined severity cost.

The absolute invalidity threshold, noninferiority margin and severity limit must come from the benchmark rules and your engineering requirements, not from the observed candidate.

P12 and P13 support explicit constrained and tail-risk optimization. They do not imply that you must replace your current ES with CPO.

#### Comparison of approaches

| Formulation | Suitability for your present campaign |
|---|---|
| Binary hard rejection during search | Low efficiency when measurements are noisy and many candidates are rejected |
| Continuous penalty | Useful for search guidance, but permits objective trade-offs if used alone |
| Adaptive Lagrangian | Useful when constraint estimates are sufficiently informative |
| Feasibility-first ranking with graded violations | **Recommended for the next ES round** |
| CVaR stability cost | Useful where rare severe failures matter |
| Full constrained-MDP retraining | Potential future research direction; unnecessary for the current last-layer search |

#### Recommended next-round ranking rule

<box border radius="lg" padding={3} gap={2}>
  <row align="center">
    <box background="surface" border radius="md" padding={2} flex={1} align="center">
      **Evaluate candidate**
      <caption>Speed and stability metrics</caption>
    </box>
  </row>
  <box align="center"><icon name="arrow-down" color="secondary"/></box>
  <grid columns={2} gap={2}>
    <grid-item>
      <box border radius="md" padding={2}>
        <text color="success" weight="medium">Feasible candidate</text>
        Rank by primary board-shaped fitness.
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={2}>
        <text color="danger" weight="medium">Infeasible candidate</text>
        Rank by degree of constraint violation.
      </box>
    </grid-item>
  </grid>
  <box align="center"><icon name="arrow-down" color="secondary"/></box>
  <box background="surface" border radius="md" padding={2} align="center">
    **Optimizer update**
    <caption>Retain information about directions toward feasibility</caption>
  </box>
  <box align="center"><icon name="arrow-down" color="secondary"/></box>
  <box border radius="md" padding={2} align="center">
    **Independent confirmation**
    <caption>Hard stability and performance gates. No trade-off permitted.</caption>
  </box>
</box>

You can use infeasible samples to learn which parameter directions improve feasibility without permitting any infeasible policy to be accepted as the champion.

This is a particularly important distinction for high-dimensional ES, where a hard rejection mechanism can discard useful directional information.

#### Separate stability metrics by semantics

Your 424 versus 273 fall events are a descriptive increase of approximately 55%. But these counts alone do not identify the relevant failure probability.

| Metric | Interpretation |
|---|---|
| DNF probability | Failure to complete the task |
| Official invalidity probability | Failure under the server's acceptance rules |
| Pre-finish fall probability | Failure during competitive locomotion |
| Post-finish fall probability | Stability after completion |
| Fall-event count | Repeated failure burden |
| Fall severity and recovery time | Engineering consequences |

Repeated falls within a seed are correlated events. They must not be treated as independent Bernoulli observations.

Zero DNF is also not equivalent to zero invalidity or zero instability.

For the confirmation gate, estimate paired changes at the seed level. If the server's validity criterion is known, reproduce it directly. Otherwise, mark the local safety gate `PROXY_ONLY` until calibrated.

---

### 4.5 Failure mode 5 — Local proxy versus board metric

**Verdict: your same-policy-byte calibration is correctly designed at the artifact-identity level but underpowered at the measurement-agreement level.**

<card gap={3}>
  <title>Current calibration evidence</title>
  <table>
    <table-row>
      <table-cell>Policy</table-cell>
      <table-cell align="end">Local</table-cell>
      <table-cell align="end">Official</table-cell>
      <table-cell align="end">Difference*</table-cell>
    </table-row>
    <table-row>
      <table-cell>A</table-cell>
      <table-cell align="end">2.2701</table-cell>
      <table-cell align="end">2.270</table-cell>
      <table-cell align="end">−0.1 ms</table-cell>
    </table-row>
    <table-row>
      <table-cell>B</table-cell>
      <table-cell align="end">2.2318</table-cell>
      <table-cell align="end">2.233</table-cell>
      <table-cell align="end">+1.2 ms</table-cell>
    </table-row>
  </table>
  <svg viewBox="0 0 340 110" width="100%">
    <rect x="44" y="25" width="252" height="46" fill="#64748b" opacity=".1" rx="4"/>
    <line x1="170" y1="15" x2="170" y2="78" stroke="currentColor" strokeDasharray="3 3" opacity=".5"/>
    <line x1="44" y1="71" x2="296" y2="71" stroke="currentColor" opacity=".4"/>
    <circle cx="167.3" cy="40" r="5" fill="#2563eb"/>
    <circle cx="202.2" cy="59" r="5" fill="#0d9488"/>
    <text x="157" y="33" fontSize="10" textAnchor="end" fill="currentColor">A</text>
    <text x="211" y="54" fontSize="10" fill="currentColor">B</text>
    {#each [-4.7,0,4.7] as x}
      <text x={170+x*126/4.7} y="86" fontSize="10" fill="currentColor" textAnchor="middle">{x===0?"0":x>0?"+4.7":"−4.7"}</text>
    {/each}
    <text x="170" y="103" fontSize="10" fill="currentColor" textAnchor="middle">Official − local (ms)</text>
  </svg>
  <caption>*Official minus local. Shading represents the reported board sampling SD of 4.7 ms in either direction, not a confidence interval or demonstrated agreement limit.</caption>
</card>

Two small discrepancies are encouraging. They do not establish practical equivalence.

The observed discrepancy can be decomposed as:

\[
D_{\pi,r}
=
b_\pi+
\varepsilon_{\mathrm{board},r}
-\varepsilon_{\mathrm{local},r}
\]

where \(b_\pi\) may itself depend on policy characteristics.

The fact that the observed discrepancies are smaller than the reported sampling standard deviation does not show that \(b_\pi\) is negligible.

Drawing on P18 and P19, establish three separate calibration levels.

| Level | Calibration test | Purpose |
|---|---|---|
| C1 — Execution parity | Same policy, same seed, local versus official trajectory where available | Identify numerical or execution divergence |
| C2 — Statistical agreement | Repeated official panels versus local expected panel score across policies | Estimate systematic and policy-dependent discrepancies |
| C3 — Decision agreement | Compare predicted improvement against official improvement | Establish whether the proxy supports policy promotion |

C3 is arguably the most relevant to your research. Absolute scores can be biased while policy improvements are accurately predicted, or vice versa.

#### Proposed calibration protocol

Use a preregistered calibration set spanning approximately five to eight substantially different policies, subject to official-attempt availability. Include faster, slower, stable and unstable policies rather than only successful champions.

For each policy, record the local expected board-shaped score, its uncertainty, available repeated official scores, validity outcomes and policy hash.

Report systematic bias with an interval, policy-level differences, limits of agreement and prediction uncertainty for a future official attempt.

If your smallest meaningful improvement is 10 ms, an illustrative equivalence margin of ±5 ms could be a reasonable starting proposal. It is not yet a validated margin for your benchmark.

Pass the equivalence gate only if the appropriate confidence interval for bias lies entirely inside the frozen equivalence margin. Separately assess prediction errors and validity agreement.

**Do not conflate these two statements:**

- Average local-to-board bias is acceptably small.
- A new individual official attempt can be predicted within ±5 ms.

The second is substantially stronger.

Your current status should be:

`CALIBRATION_PRELIMINARY — TWO_ANCHORS_CONSISTENT_WITH_REPORTED_SAMPLING_VARIATION`

Not:

`LOCAL_BOARD_EQUIVALENCE_ESTABLISHED`

---

### 4.6 Failure mode 6 — Causal language without a training counterfactual

**Verdict: paired evaluation seeds are necessary for efficient policy comparison, but they do not substitute for independently replicated training interventions.**

Your experimental hierarchy has two distinct stochastic processes:

<box border radius="lg" padding={3} gap={2}>
  <title size="md">Recommended randomized-block design</title>
  <svg viewBox="0 0 340 236" width="100%">
    <rect x="85" y="6" width="170" height="30" rx="5" fill="#64748b" fillOpacity=".12" stroke="#64748b"/>
    <text x="170" y="25" textAnchor="middle" fontSize="11" fontWeight="600" fill="currentColor">Frozen parent checkpoint</text>
    <g stroke="#64748b" strokeWidth="1.2" fill="none">
      <path d="M170 36 V45 H57 V55 M170 45 V55 M170 45 H283 V55"/>
    </g>
    {#each [0,1,2] as i}
      <rect x={5+i*113} y="55" width="104" height="172" rx="6" stroke="#64748b" strokeOpacity=".5" fill="#64748b" fillOpacity=".04"/>
      <text x={57+i*113} y="73" textAnchor="middle" fontWeight="600" fontSize="11" fill="currentColor">Training block {i+1}</text>
      <rect x={12+i*113} y="86" width="43" height="37" rx="4" fill="#64748b" fillOpacity=".16"/>
      <rect x={59+i*113} y="86" width="43" height="37" rx="4" fill="#0d9488" fillOpacity=".16"/>
      <text x={33+i*113} y="101" fontSize="9" fill="currentColor" textAnchor="middle">Control</text>
      <text x={80+i*113} y="101" fontSize="9" fill="#0d9488" textAnchor="middle">Treat.</text>
      <text x={33+i*113} y="114" fontSize="9" fill="currentColor" textAnchor="middle">0.10</text>
      <text x={80+i*113} y="114" fontSize="9" fill="#0d9488" textAnchor="middle">0.05</text>
      <path d={`M${33+i*113} 123 V132 H${57+i*113} V140 M${80+i*113} 123 V132 H${57+i*113}`} fill="none" stroke="#64748b"/>
      <rect x={12+i*113} y="140" width="90" height="37" rx="4" fill="#2563eb" fillOpacity=".12"/>
      <text x={57+i*113} y="155" fontSize="9" fill="currentColor" textAnchor="middle">Shared evaluation</text>
      <text x={57+i*113} y="168" fontSize="9" fill="currentColor" textAnchor="middle">seed panel</text>
      <path d={`M${57+i*113} 177 V189`} stroke="#64748b"/>
      <rect x={23+i*113} y="189" width="68" height="25" rx="4" fill="#64748b" fillOpacity=".12"/>
      <text x={57+i*113} y="205" fontSize="12" fill="currentColor" textAnchor="middle">Δ{i+1}</text>
    {/each}
  </svg>
  <caption>Three independently generated training blocks, each containing two matched-budget arms. Evaluation seeds are paired within and may be shared across blocks.</caption>
</box>

Let \(r\) denote a training-randomness block and \(s\) an evaluation seed.

For intervention \(a\) and fixed budget \(b\), the generated policy is

\[
\pi_{a,b,r}
=\operatorname{Train}(\pi_0,a,b,r).
\]

The training-intervention estimand is

\[
\tau_b=
\mathbb E_r
\left[
J(\pi_{1,b,r})-J(\pi_{0,b,r})
\right].
\]

Contrast this with a frozen-policy comparison:

\[
\Delta_{\mathrm{policy}}
=J(\pi_B)-J(\pi_A).
\]

These answer different scientific questions.

#### Common random numbers: recommended implementation

P07 supports the use of common random numbers to reduce comparison variance. Apply this separately at each level.

| Randomness source | Required treatment |
|---|---|
| Parent checkpoint | Identical within a training block |
| Training initialization | Identical where relevant within a block |
| Environment initialization | Matched exogenous randomness where practicable |
| Exploration randomness | Matched streams where semantically meaningful |
| Evaluation seeds | Identical between the compared policies |
| Independent training blocks | Independently generated randomness manifests |
| Execution order | Randomized or balanced to control operational drift |

Do not assume that assigning both training arms `seed=1201` guarantees common random numbers. Once policies diverge, episode termination, resets and random-number consumption can diverge too.

Prefer explicit substreams or keyed randomness tied to the relevant event, where possible. Record the achieved coupling and measure whether pairing actually reduces variance.

#### What each replication count permits

| Independent matched training pairs | Recommended claim status |
|---:|---|
| 1 | Conditional intervention case study |
| 2–3 | Preliminary replicated intervention evidence |
| 5–6 | Small confirmatory experiment, if prospectively powered and supported by an appropriate test |
| More than 6 | Determined by measured variance and required effect size, not by a universal rule |

Five or six is not a magical threshold. As an illustration of small-sample limitations, even if every paired difference has the same favorable sign, an exact two-sided sign test with five independent pairs cannot attain \(p<0.05\); its minimum possible p-value is 0.0625.

With six pairs, that minimum becomes 0.03125.

A parametric test could have greater power, but at very small sample sizes its distributional assumptions become especially consequential.

**Your 384 evaluation seeds cannot turn one training pair into 384 independent observations about the effect of reward reweighting.**

This should become a machine-enforced rule in your ledger.

---

### 4.7 Failure mode 7 — Small-n everything

**Verdict: introduce separate power budgets for policy evaluation and training-intervention attribution.**

The present MDE problem cannot be solved with a single sample-size number.

<grid columns={2} gap={2}>
  <grid-item>
    <card gap={1}>
      <caption>Evaluation uncertainty</caption>
      <title>24–384 seeds</title>
      How precisely can we compare frozen policy artifacts?
    </card>
  </grid-item>
  <grid-item>
    <card gap={1}>
      <caption>Training uncertainty</caption>
      <title>Independent runs</title>
      How consistently does the intervention produce improvements?
    </card>
  </grid-item>
  <grid-item>
    <card gap={1}>
      <caption>Selection uncertainty</caption>
      <title>Adaptive search</title>
      How much of the development gain is caused by selecting favorable noise?
    </card>
  </grid-item>
  <grid-item>
    <card gap={1}>
      <caption>Measurement uncertainty</caption>
      <title>Evaluator parity</title>
      How accurately does local evaluation predict official evaluation?
    </card>
  </grid-item>
</grid>

#### Recommended confirmation inference for DG-14

For the 384-seed confirmation band, there are two reasonable statistical implementations:

| Method | Strength | Limitation |
|---|---|---|
| 16 preassigned, disjoint panels of 24 seeds | Simple, directly competition-shaped and easily audited | Only 16 independent panels under IID sampling; results depend on partition |
| Exact U-statistic over all 384 seed pairs | Uses all observations and avoids dependence on one arbitrary partition | Requires carefully implemented uncertainty estimation |

For the current frozen round, preserve whichever corrected implementation was actually preregistered.

For the next round, I recommend evaluating the U-statistic against the disjoint-panel estimator and adopting it only after the uncertainty procedure is validated.

The bootstrap should resample paired seed rows, not separately resample each policy's observations. Recompute the complete panel-score estimators inside every bootstrap replication:

\[
\Delta^{*(b)}
=\widehat J_m^{*(b)}(\pi_B)
-\widehat J_m^{*(b)}(\pi_A).
\]

Do not treat millions of overlapping 24-seed subsets as independent samples.

Validate coverage through synthetic data with skewed performance, ties, mixed gait regimes and DNF point masses. An unvalidated bootstrap interval is not automatically reliable merely because the bootstrap uses many replicates.

If the seed list is deterministic and was not sampled from a defined population, the observed result is exact for that finite list. Population-level confidence intervals then require additional sampling or modeling assumptions.

#### Prospective MDE calculator

For a two-sided paired comparison at 5% significance and 80% power, a first-order normal approximation is

\[
\mathrm{MDE}\approx
\frac{2.80\,\sigma_\Delta}{\sqrt n}.
\]

For training attribution, \(\sigma_\Delta\) must be the standard deviation of independent matched **training-block effects**, not individual evaluation-seed effects.

{@body const [sd,setSd]=DIL.useState(20)}
{@body const [n,setN]=DIL.useState(6)}
{@body const [target,setTarget]=DIL.useState(10)}
<card gap={3}>
  <title>Paired experiment power planner</title>
  <caption>Illustrative planning assumptions, not measured DuckBench training variance.</caption>
  <box gap={1}>
    <row align="center">
      <label>SD of paired effects</label>
      <spacer/>
      <title size="md" color="default" tabularNums={true}>{sd} ms</title>
    </row>
    <slider min={5} max={60} step={1} value={sd} onChange={setSd}/>
    <row justify="between"><caption>5 ms</caption><caption>60 ms</caption></row>
  </box>
  <box gap={1}>
    <row align="center">
      <label>Independent training pairs</label>
      <spacer/>
      <title size="md" color="default" tabularNums={true}>{n}</title>
    </row>
    <slider min={2} max={100} step={1} value={n} onChange={setN}/>
  </box>
  <box gap={1}>
    <row align="center">
      <label>Target detectable effect</label>
      <spacer/>
      <title size="md" color="default" tabularNums={true}>{target} ms</title>
    </row>
    <slider min={5} max={60} step={1} value={target} onChange={setTarget}/>
  </box>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>Approximate MDE</caption>
      <title size="2xl" color={2.8*sd/Math.sqrt(n)<=target?"success":"default"} tabularNums={true}>{(2.8*sd/Math.sqrt(n)).toFixed(1)} ms</title>
    </grid-item>
    <grid-item>
      <caption>Pairs required for target</caption>
      <title size="2xl" tabularNums={true}>{Math.ceil((2.8*sd/target)**2)}</title>
    </grid-item>
  </grid>
  <svg viewBox="0 0 330 136" width="100%">
    {#each [0,1,2,3] as k}
      <line x1="35" x2="320" y1={12+k*34} y2={12+k*34} stroke="currentColor" opacity=".12" strokeDasharray="3 3"/>
      <text x="29" y={16+k*34} fontSize="9" textAnchor="end" fill="currentColor">{Math.round(Math.max(60,2.8*sd/Math.sqrt(2))*(1-k/3))}</text>
    {/each}
    <path d={Array.from({length:99},(_,i)=>`${i===0?"M":"L"}${35+i*285/98},${114-102*(2.8*sd/Math.sqrt(i+2))/Math.max(60,2.8*sd/Math.sqrt(2))}`).join(" ")} fill="none" stroke="#0d9488" strokeWidth="2.4"/>
    <line x1="35" x2="320" y1={114-102*target/Math.max(60,2.8*sd/Math.sqrt(2))} y2={114-102*target/Math.max(60,2.8*sd/Math.sqrt(2))} stroke="#d97706" strokeDasharray="4 3"/>
    <circle cx={35+(n-2)*285/98} cy={114-102*(2.8*sd/Math.sqrt(n))/Math.max(60,2.8*sd/Math.sqrt(2))} r="4.5" fill="#0d9488"/>
    {#each [2,25,50,75,100] as x}
      <text x={35+(x-2)*285/98} y="130" fontSize="10" fill="currentColor" textAnchor="middle">{x}</text>
    {/each}
  </svg>
  <row align="center" gap={3}>
    <row gap={1} align="center"><box size="9px" radius="full" background="#0d9488"/><caption>MDE (ms)</caption></row>
    <row gap={1} align="center"><box size="9px" radius="full" background="#d97706"/><caption>Target effect</caption></row>
  </row>
  <caption>Normal approximation only. Final power calculations must account for the actual test, small-sample corrections, multiplicity and variance-estimation uncertainty.</caption>
</card>

For example, the approximate requirements for detecting a 10 ms training-intervention effect are:

| SD across paired training effects | Approximate required pairs |
|---:|---:|
| 10 ms | 8 |
| 20 ms | 32 |
| 30 ms | 71 |

This is why resolving a 10 ms difference between two already-trained policies can be relatively inexpensive, while establishing that a particular training recipe reliably produces a 10 ms improvement can be much more expensive.

The proper campaign response is not necessarily to increase the budget dramatically. It is to match the strength of the scientific claim to the available replication.

#### Three-way inferential decision

Freeze a smallest effect size of interest, for example \(\delta=10\) ms, subject to your approval.

For a lower-is-better intervention effect, use the following classification:

<box border radius="lg" padding={2}>
  <svg viewBox="0 0 340 201" width="100%">
    <rect x="18" y="23" width="110" height="150" fill="#16a34a" fillOpacity=".07"/>
    <rect x="128" y="23" width="136" height="150" fill="#64748b" fillOpacity=".07"/>
    {#each [{y:46,l:"Meaningful improvement",x1:29,x2:116,c:"#16a34a"},{y:81,l:"Inconclusive magnitude",x1:92,x2:180,c:"#d97706"},{y:116,l:"Practical equivalence",x1:165,x2:230,c:"#64748b"},{y:151,l:"Degradation",x1:273,x2:320,c:"#dc2626"}] as r}
      <text x="18" y={r.y-7} fontSize="10" fill="currentColor">{r.l}</text>
      <line x1={r.x1} x2={r.x2} y1={r.y} y2={r.y} stroke={r.c} strokeWidth="2.5"/>
      <line x1={r.x1} x2={r.x1} y1={r.y-4} y2={r.y+4} stroke={r.c}/>
      <line x1={r.x2} x2={r.x2} y1={r.y-4} y2={r.y+4} stroke={r.c}/>
      <circle cx={(r.x1+r.x2)/2} cy={r.y} r="3.5" fill={r.c}/>
    {/each}
    <line x1="128" x2="128" y1="18" y2="177" stroke="#16a34a" strokeDasharray="3 3"/>
    <line x1="196" x2="196" y1="18" y2="177" stroke="currentColor" opacity=".7" strokeDasharray="3 3"/>
    <line x1="264" x2="264" y1="18" y2="177" stroke="#dc2626" opacity=".6" strokeDasharray="3 3"/>
    <text x="128" y="190" fontSize="11" textAnchor="middle" fill="currentColor">−10 ms</text>
    <text x="196" y="190" fontSize="11" textAnchor="middle" fill="currentColor">0</text>
    <text x="264" y="190" fontSize="11" textAnchor="middle" fill="currentColor">+10 ms</text>
  </svg>
  <caption>Illustrative confidence intervals with a ±10 ms practical-equivalence region.</caption>
</box>

The primary result can be meaningful improvement, practical equivalence, or inconclusive. Confirmed degradation should be recorded separately.

A confidence interval excluding zero establishes evidence of a directional effect under the test assumptions; it does not necessarily establish an improvement of at least 10 ms.

A failed improvement gate is also not proof that the lever has no effect.

This distinction is essential for your existing `CEX` semantics.

---

## 5. Concrete protocol upgrade — proposed attribution contract v2

The following gate table is my proposed synthesis of the literature. It is not a published standard.

| Gate | Required evidence | Failure disposition |
|---|---|---|
| AT01 — Estimand | Primary endpoint, population, intervention, budget, comparator and attribution level frozen | BLOCKED |
| AT02 — Artifact identity | Policy, parent checkpoint, evaluator and configuration hashes | BLOCKED |
| AT03 — Evaluator validity | Serial/parallel parity where used; repeatability and endpoint tests | BLOCKED |
| AT04 — Experimental control | Matched-budget arms; intervention-only configuration diff | A2 BLOCKED |
| AT05 — Randomness | Independent training blocks and paired evaluation manifests | A2 BLOCKED if absent |
| AT06 — Power | SESOI, expected variance, sample size, test and error rates | EXPLORATORY_ONLY if insufficient |
| AT07 — Selection isolation | Development-only search, one frozen finalist and untouched confirmation band | A1 BLOCKED if contaminated |
| AT08 — Performance | Primary competition-shaped effect and valid uncertainty interval | PASS / FAIL / INCONCLUSIVE |
| AT09 — Stability | Preregistered absolute safety and relative noninferiority gates | PROMOTION_BLOCKED if unmet |
| AT10 — Mechanism readout | Predeclared physical readout, measurement validation and effect direction | A3 HYPOTHESIS_ONLY |
| AT11 — Mechanism challenge | Suppression, rescue or another genuinely identifying intervention | A3 NOT_ISOLATED if absent |
| AT12 — Transfer | Independent checkpoints, environments or tasks | A4 NOT_TESTED if absent |

### Important architectural improvement: separate verdicts

Do not replace these gates with one aggregate PASS/FAIL.

A single experiment can legitimately produce:

```yaml
performance_verdict: PASS
stability_verdict: FAIL
training_attribution: NOT_IDENTIFIED
mechanism_attribution: HYPOTHESIS_SUPPORTED
promotion_authorized: false
```

This preserves all useful research findings without authorizing an unsafe or noncompliant policy.

It also avoids discarding a potentially valuable mechanism because the particular controller implementation failed a deployment requirement.

### Ledger extension

I recommend preserving your existing six record types and adding the following typed objects or equivalent fields:

| Record | Responsibility |
|---|---|
| `HYP` | Falsifiable scientific hypothesis |
| `EST` | Exact estimand definition |
| `CTR` | Treatment–control contrast |
| `RNG` | Randomness and experimental-unit manifest |
| `MEC` | Proposed mechanism and competing explanations |
| `CAL` | Measurement agreement and validity evidence |
| `DEC` | Gate decision and permitted claim scope |

Example of a revised claim record for the current smoothness intervention:

<CodeBlock language="yaml">
claim_type: CLM
attribution_level: A1

intervention:
  name: action_rate_smoothness
  baseline: 0.10
  treatment: 0.05

contrast:
  type: observational_configuration_comparison
  matched_training_budget: false
  baseline_steps: 29200000
  treatment_steps: 59400000

outcome:
  observed_change_ms: -38
  estimand: frozen_policy_performance

mechanism:
  proposed: increased_gait_cadence
  status: HYPOTHESIS_SUPPORTED
  causal_mediation_identified: false

stability:
  baseline_fall_events: 273
  candidate_fall_events: 424
  baseline_dnf: 0
  candidate_dnf: 0

attribution:
  training_effect: NOT_IDENTIFIED
  mechanism_effect: NOT_IDENTIFIED

prohibited_claims:
  - smoothness_caused_38ms_improvement
  - cadence_is_the_identified_causal_mediator
</CodeBlock>

This example represents the maximum intended A1 claim scope; actual A1 confirmation status still depends on AT07–AT08 evidence.

### Validator rules to implement

| Rule | Enforcement |
|---|---|
| V01 | An A2 claim must reference a controlled training contrast. |
| V02 | Evaluation-seed count cannot populate independent-training-replication count. |
| V03 | All primary conclusions must match the frozen estimand hash. |
| V04 | A3 cannot be inferred solely from correlation or deterministic decomposition of the outcome. |
| V05 | Shared or overlapping evaluation subsets cannot be counted as independent experimental units. |
| V06 | An unsuccessful improvement test cannot automatically generate a general no-effect CEX. |
| V07 | Calibration claims must include their policy population, uncertainty and equivalence margin where applicable. |
| V08 | Exploratory and confirmatory data access must remain distinguishable and auditable. |
| V09 | Stability failure blocks promotion but does not erase valid performance evidence. |
| V10 | External LLM approval cannot satisfy an empirical-evidence requirement. |

The major upgrade is that the validator no longer merely checks whether a claim has evidence. It checks whether **the type of evidence is sufficient to authorize that type of claim**.

That is the difference between an experiment-tracking system and a scientific attribution system.

---

## 6. What to change now versus next round

Given that DG-14 is already running, and you have only a few hours of additional budget, I would not redesign the running experiment.

### 6.1 This round — immediate changes

| Priority | Action | Estimated computational cost |
|---|---|---|
| P0 | Preserve the frozen DG-14 protocol, including the approved amendments | None |
| P0 | Downgrade the existing −38 ms causal claim to a combined-configuration comparison | None |
| P0 | Separate policy performance, training attribution, mechanism attribution and stability verdicts | None |
| P0 | Preserve the one-finalist, one-shot 384-seed confirmation | Already budgeted |
| P1 | Implement and unit-test the exact finite-panel estimator on synthetic or development data | Negligible relative to training |
| P1 | Reclassify public competitor trajectories as external behavioral references | None |
| P1 | Add contact-derived cadence, stride displacement and phase-specific falls to existing replay diagnostics, if the recorded signals permit | Replay/analysis only |
| P2 | Run a matched-budget original-recipe control if sufficient compute and the exact parent checkpoint are available | One additional long training run |

The highest-value additional training experiment is the missing original-recipe, long-budget control.

However, if the historical candidate was adaptively selected, retrospectively adding a control does not transform the historical comparison into a fully prospective randomized experiment. It remains valuable supplementary evidence.

I would prioritize completing the current competition search and its frozen confirmation over initiating a new six-pair causal experiment that cannot be completed within the available budget.

### 6.2 Next round — mandatory structural changes

The next round should have two explicitly different experimental lanes.

<grid columns={2} gap={3}>
  <grid-item>
    <box border radius="lg" padding={3} gap={2}>
      <icon name="trophy" size="2xl"/>
      **Competition lane**

      Goal: discover a faster valid policy.

      <divider/>
      <text size="sm">Adaptive ES/CEM or RL search</text>
      <text size="sm">Fixed development band</text>
      <text size="sm">Board-shaped fitness</text>
      <text size="sm">Graded feasibility guidance</text>
      <text size="sm">One-shot independent confirmation</text>
      <divider/>
      <caption>Primary output</caption>
      **A1 policy improvement**
    </box>
  </grid-item>
  <grid-item>
    <box border radius="lg" padding={3} gap={2}>
      <icon name="flask-conical" size="2xl"/>
      **Research lane**

      Goal: establish why an intervention works.

      <divider/>
      <text size="sm">Matched-budget training arms</text>
      <text size="sm">Independent training blocks</text>
      <text size="sm">Prospective power calculation</text>
      <text size="sm">Physical mechanism probes</text>
      <text size="sm">Suppression and rescue tests</text>
      <divider/>
      <caption>Primary output</caption>
      **A2/A3 attribution**
    </box>
  </grid-item>
</grid>

These lanes should share the evaluator, policy serialization, evidence schema and physical diagnostics.

They should not share statistical authority.

A competition search is allowed to adaptively select the best candidate. A research experiment must establish whether the specified intervention has a reproducible effect under controlled conditions.

For an ES intervention, the same distinction applies: one successful ES search establishes the performance of the discovered policy, not the expected advantage of ES, last-layer restriction, a mutation scale or a particular constraint-ranking method. Those require replicated search-level controls at matched evaluation budgets.

### 6.3 What should never change

| Permanent principle | Reason |
|---|---|
| Immutable frozen protocol and evidence artifacts | Prevents retrospective rewriting of scientific commitments |
| Refuted claims remain in the ledger | Preserves institutional knowledge and prevents repeating failed experiments |
| Independent confirmation data cannot guide candidate selection | Prevents selection leakage |
| Official metric must be reproduced semantically before comparison | Prevents objective mismatch |
| Stability constraints cannot be relaxed merely because a candidate is faster | Preserves acceptance integrity |
| Claim strength cannot exceed experimental identification strength | Prevents causal overstatement |
| Negative results must retain their tested operating conditions | Prevents unjustified generalization |

If a frozen protocol is discovered to contain a material flaw, record an amendment or abort the confirmatory interpretation. Do not quietly repair the protocol after seeing its results.

---

## 7. Referee-style overclaim audit

These are the statements I would challenge in a manuscript or external technical review.

| Current or implied claim | Verdict | Defensible replacement |
|---|---|---|
| Halving the smoothness brake caused a 38 ms improvement | **REJECT** | A configuration combining reduced smoothness penalty and increased training budget improved by 38 ms; individual contributions are unidentified. |
| Increased cadence is the mechanism responsible for the improvement | **DOWNGRADE** | The faster policy exhibits increased cadence with approximately unchanged cycle count, consistent with the proposed mechanism. |
| The reward defines the boundary of the local basin | **REJECT AS ESTABLISHED FACT** | The observed results motivate a hypothesis that reward structure restricts accessible improvement under the tested optimization procedure. |
| There is no local-to-board bias | **DOWNGRADE** | Two identical-policy comparisons produced small discrepancies relative to reported board sampling variation. Equivalence remains unestablished. |
| Public competitor trajectories are counterfactuals | **REJECT TERMINOLOGY** | Public competitor trajectories provide external behavioral benchmarks and generate intervention hypotheses. |
| 384 evaluation seeds establish a causal training effect | **REJECT** | They estimate performance uncertainty for particular trained policy artifacts, conditional on the training realizations. |
| No DNF means the policy is stable | **REJECT** | Both policies completed all evaluated seeds, but their fall-event counts differed. |
| A failed lever experiment refutes the lever | **SCOPE LIMITATION** | The specified implementation failed to demonstrate the required effect within the tested parameter range, budget and environment. |
| An LLM-approved protocol is independently validated | **DOWNGRADE** | The protocol underwent external model-based methodological review. |
| Searching 1,806 parameters establishes a local optimum | **REJECT** | No further improvement was found within the tested search subspace, procedure and budget. |
| A successful development search validates the intervention | **REJECT** | The development result identifies a candidate requiring independent confirmation. |

The most serious overclaims are the first three. They directly affect whether your research contributes knowledge about an intervention, rather than merely documenting a successful policy.

### Specific concern about the local-basin conclusion

A plateau under PPO or a failed ES search does not establish that a local basin exists in a mathematical sense.

Several explanations remain compatible with the same observation: insufficient exploration, inappropriate perturbation scale, low signal-to-noise ratio, poor conditioning, restricted parameter subspace, feasibility boundaries or inadequate search budget.

You may distinguish them through controlled perturbation experiments, but the optimizer's inability to find a better point does not itself identify the cause of that inability.

The permissible claim must specify the neighborhood, parameter subspace, perturbation distribution, feasible set and search budget.

---

## 8. What generalizes beyond DuckBench?

Your framework contains both genuinely general scientific methodology and event-specific implementations.

| Component | Generalizability |
|---|---|
| Typed claim-evidence graph | General |
| Frozen estimand and protocol | General |
| Attribution levels A0–A4 | General |
| Matched-budget randomized blocks | General |
| Separation of training and evaluation uncertainty | General |
| Mechanism suppression and rescue | General |
| Optimization separated from feasibility | General |
| Physical readout contract | General interface; task-specific measurements |
| Local versus external evaluator calibration | General interface |
| Best-12-of-24 estimator | Benchmark-specific instance of a general finite-panel estimator |
| 32 development / 384 confirmation seeds | Campaign-specific |
| 10 ms meaningful effect | Event-specific |
| Last-layer 1,806-parameter search | Policy-specific |
| Smoothness coefficient and cadence hypothesis | Mechanism-specific |

This distinction suggests the correct software architecture:

<box border radius="lg" padding={3} gap={2}>
  <box border radius="md" padding={3} align="center">
    **Layer 1 — Scientific attribution kernel**

    <caption>Estimands · controls · evidence types · uncertainty · claim authorization</caption>
  </box>
  <box align="center"><icon name="arrow-down-up" color="secondary"/></box>
  <box border radius="md" padding={3} align="center">
    **Layer 2 — Policy optimization and evaluation framework**

    <caption>RL / ES / CEM · artifacts · seed management · constraints · mechanism probes</caption>
  </box>
  <box align="center"><icon name="arrow-down-up" color="secondary"/></box>
  <grid columns={3} gap={2}>
    {#each ["Sprint","Other locomotion","Other embodied tasks"] as task}
      <grid-item>
        <box background="surface-secondary" radius="md" padding={2} align="center">
          <text weight="medium" size="sm" textAlign="center">{task}</text>
          <caption textAlign="center">Task adapter</caption>
        </box>
      </grid-item>
    {/each}
  </grid>
</box>

The attribution kernel must not know that DuckBench uses 12 of 24 seeds, that a nonfinish costs 30 seconds, or that the robot has a particular gait frequency.

Those belong in the task adapter and its registered measurement contracts.

This is the architectural change most likely to turn your competition experience into a reusable research methodology.

---

## 9. Overall assessment

The following ratings are my qualitative methodological assessment, not externally benchmarked measurements.

<card gap={3}>
  {#each [{n:"Evidence traceability",v:94},{n:"Experimental governance",v:86},{n:"Frozen-policy evaluation",v:80},{n:"Objective alignment",v:75},{n:"Stability methodology",v:65},{n:"Statistical power planning",v:48},{n:"Training causal attribution",v:35},{n:"Physical mechanism identification",v:40},{n:"External validity",v:30}] as d}
    <box gap={1}>
      <row align="center">
        <text size="sm">{d.n}</text>
        <spacer/>
        <text weight="medium" tabularNums={true}>{d.v}/100</text>
      </row>
      <box height="7px" background="surface-tertiary" radius="full" clip>
        <box height="7px" background={d.v>=80?"#0d9488":d.v>=60?"#64748b":"#d97706"} width={`${d.v}%`} radius="full"/>
      </box>
    </box>
  {/each}
</card>

Your strongest asset is the combination of evidence provenance, frozen evaluation contracts and retained negative results. Your weakest area is the transition from a measured performance improvement to an identified causal explanation.

I would not recommend spending the next research cycle building a more elaborate experiment tracker, replacing PPO or introducing a more sophisticated ES algorithm merely for methodological reasons.

The three highest-value investments are:

| Rank | Improvement | Research value |
|---:|---|---|
| 1 | Attribution hierarchy and matched-budget counterfactual design | Prevents incorrect causal conclusions |
| 2 | Exact finite-panel scoring estimator and hierarchical uncertainty | Aligns optimization, confirmation and statistical inference |
| 3 | Physical mechanism suppression, rescue and alternative-explanation controls | Turns behavioral observations into experimentally testable mechanisms |

### Review limitations

The literature and repository identifiers were retrieved through actual web and GitHub searches. This was a targeted methodological review, not an exhaustive systematic literature review. I have not executed the proposed estimator, reproduced your raw training evidence, validated bootstrap coverage or inspected the official server's precise invalidity rules.

The proposed gate thresholds, calibration sample sizes and experimental priorities are design recommendations. They should be frozen only after checking their compatibility with your actual budget, seed-generation process and benchmark acceptance contract.

## Final recommendation

**APPROVE the existing framework as an experiment-governance and evidence-provenance system. Require substantial revision before treating it as a causal-mechanism attribution system.**

The central scientific question for the next version should no longer be simply:

> Did this intervention produce a faster policy?

It should be:

> Under a controlled training budget and a defined stochastic population, does the intervention reproducibly improve the intended performance functional while satisfying stability constraints, and can that improvement be causally attributed to an independently testable physical mechanism?

If your ledger can enforce the evidentiary requirements implicit in that question, you will have a research framework that is useful well beyond this particular DuckBench campaign.
