# KB Audit v2 — 在线文献核验与漏论文探测（设计）

- 日期：2026-12-26
- 状态：待批准
- 出处：所有者指示「对整个本体、知识库做全面检查：每一个定义、关系、论文、引用重新确认，检查是否有遗漏的论文；先做一个框架，以后定期使用」+ 后续「应该去找一个 github 成熟的框架」「使用 superpowers 设计」
- 依赖：`kb/K58-audit-protocol.md`（v1，离线 D1–D6，`scripts/kb/audit.py`）

## 1. 目标与为什么

现有 K58 v1 的 `audit.py` 能查结构/语义/字段/引用元数据/覆盖/时效，但**从不联网**：

- 34 条 `LiteratureSource` 的 VERIFIED 标记只在登记时查过一次；之后论文元数据（作者/年份/标题）写错、URL 换了、标识符指错论文，离线永远发现不了。
- 7 条 `lit-unverified`（无 VERIFIED source_ref）和标题合并后遗留的字段冲突，没有自动重核。
- 「是否遗漏了该有的论文」只看手写的 13 条基线关键词表，不查引文网络。

v2 在保持 v1 离线层（秒级、stdlib-only、`test_gates.py` 全绿）不变的前提下，增加**在线腿**：

1. **D7 文献核验**：对全部 34 条 LIT 重新向 OpenAlex（主）+ Crossref/arXiv（兜底）查询，逐字段比对 title / authors / year / venue，给出诚实判定（失败≠伪造）。
2. **D8 漏论文探测**：以库内 LIT 为种子做引文雪球（forward：谁引用了它；backward：它引用了谁），加按 scope 关键词检索，输出「库内缺的、引文网络支撑高」的候选清单，**交人工裁决，不自动写入**。
3. 补 v1 自称有但代码里没有的检查：README 计数 vs 实际 build 实数（D6），`verify_citations.py` 纳入在线腿，`audit-history.jsonl` 记录每次审计趋势，ontology 必填字段表与 audit 表的一致性（单源）。

## 2. 非目标（Non-goals）

- 不做综述筛选/PDF 下载/LLM 摘要（ASReview、docxology 那类）——34 条 LIT 的库不需要筛选流水线。
- 不自动修改 KB 数据：在线腿只产出报告与候选清单；WARN/INFO 的裁决仍按 K58 §5 走人工（改 id、加实体须人工批准）。
- 不做 OKF 导出（低优先，留待以后单独决定）。
- 不引入 `.bib` 导向的核验库（citeverify/refright 等）作依赖：它们面向 bib 文件、星标低；只借鉴其判定分类。
- 不引入 findpapers：实测钉死 `lxml<5`（4.9.4），Python 3.13.9 无 wheel 只能源码编译，风险高。
- 不改变离线门禁语义：`validate.py`、`test_gates.py` 原有 17 条门禁不变。

## 3. 约束

- `scripts/kb/` 现有脚本 stdlib-only；**离线路径必须保持 stdlib-only**，无网络、无 pyalex 也能跑。
- `pyalex` 作为**可选依赖**：仅在线腿需要；导入失败时给出清晰错误（exit code 2）而不是 traceback。
- OpenAlex API key 从环境变量 `OPENALEX_API_KEY` 读取；**绝不写入仓库文件**。无 key 也能跑（每天 100 credits/IP；单实体 0 credits）。
- 网络失败/超时/限流（429）与「论文不存在」必须分开：`BLOCKED` ≠ `NOT_FOUND`（沿用 `verify_citations.py` 的诚实判定原则）。
- 报告确定性：同一输入产生同一 JSON（无时间戳、排序稳定），时间只进 `audit-history.jsonl`（那是历史，天然带时间）。
- 公开 API 友好：礼貌延迟 + 有界重试；一次全量 34 条 LIT 的请求数控制在 ~40 次以内。
- **密钥卫生**：`OPENALEX_API_KEY` 只从环境变量读取（可选回退 600 权限文件 `~/.config/duckbench-rir/openalex_key`，在仓库外）；脚本/K58/报告/日志只出现环境变量**名**，绝不出现值。`kb/generated/*.json` 会提交，报告与 API 缓存必须排除 key。
- **Key 有效性判定**：单实体查询（`/works/W…`）无 key 也成功，**不能**证明 key 有效；只用 list 查询（`/works?filter=…`）验证——看 `meta` 是否还有「No API key…free daily budget」notice、或 HTTP 403 invalid key。显式 403 / invalid-key → 判定 **`BAD_KEY`**（不是 `BLOCKED`）。
- **传输层注入**：所有 HTTP 走同一个可注入 transport callable（citeverify 模式）：`transport(url, params, headers) -> tuple[int, dict | None]`；pyalex 是带 key 的默认实现（`pyalex.config.api_key = os.environ["OPENALEX_API_KEY"]`，pyalex 0.21 原生支持 `api_key` 字段，无需裸 HTTP 回退）。离线测试用 fixture transport，不联网。
- **雪球上限（钉死，防 MuJoCo 这类 cited_by=9928 拉爆）**：backward = 单条 work 响应自带的 `referenced_works`（免费，不额外分页）；forward = 每种子一次 list 调用 `filter=cites:<openalex_id>&per-page=50&sort=cited_by_count:desc` 取**前 50**；查询检索每条取前 **10**；候选合并后按分数取前 **20**。
- 依赖记录：`pyalex==0.21` 记入 K58（安装：`python3 -m pip install pyalex`），可复现。
- 不触碰他人未提交文件（`duck-rl/…` 的 M/?? 项）。

## 4. 方案选择

### 方案 A（选定）：pyalex 在线腿 + 自写轻核验 + 离线层补洞

- `pyalex` 0.21（442★，MIT，2026-10 活跃）：覆盖 D7/D8 所需的全部原语——按 DOI/arXiv/标题查找、`referenced_works`、`cited_by`、`similar`。
- 核验逻辑自写 ~100 行（标题归一化 + 作者姓氏匹配 + 年份），因为已有 `verify_citations.py` 的 `norm_key/match` 可直接复用样式；不引入小星标 bib 核验库。
- 漏论文探测用 `referenced_works` / `cited_by` 两向雪球，候选按「被库里几条 LIT 引用 + 引用库里几条 LIT」排序。
- 优点：依赖最少、可离线单测（fetch 层可注入）、与现有审计协议一致。
- 缺点：只覆盖 OpenAlex 一个索引（对 CS/RL 覆盖足够；arXiv/Crossref 作 DOI/arXiv 兜底）。

### 方案 B（否决）：findpapers 作检索引擎

8 库统一检索 + 自带 snowball，但 `lxml<5` 在 Python 3.13 无法二进制安装（实测 dry-run 下载 4.9.4 源码包），会破坏「秒级可装」的前提；且它的 snowball 输出面向 bib/JSON，需要额外适配层。

### 方案 C（否决）：OKF bundle 作为审计载体

OKF 是交换格式（v0.3 无 schema registry、无校验工具；旧仓已废弃）。它不能替代 D1–D6 的校验，也不提供文献核验。可作未来只读导出。

## 5. 架构

```
scripts/kb/
  audit.py            # 离线 D1–D6（扩：README 计数检查、D2 未覆盖对报告、必填字段单源、
                      #             --record 追加 audit-history.jsonl） 
  lit_audit.py        # 新：在线腿 D7/D8（pyalex 可选，--offline-replay 测试模式）
  test_gates.py       # 不变（validate 变异门禁）
  test_audit_gates.py # 新：audit + lit_audit 的离线单测（fixture 驱动，无网络）
kb/generated/
  audit-report.json   # 离线审计报告（已有）
  lit-audit-report.json # 新：D7/D8 报告
  audit-history.jsonl # 新：每次审计的一行摘要（带日期/git HEAD/计数）
docs/specs/…, docs/plans/…  # 本设计与计划
kb/K58-audit-protocol.md    # 升 v2：加 D7/D8 定义、运行方式、修复纪律
```

### 5.1 lit_audit.py 接口

```
verify_lit(rec: dict, fetch: Fetcher) -> dict
    # 输入：一条 LiteratureSource（id + data + source_refs）
    # 输出：
    # {id, verdict: VERIFIED|METADATA_MISMATCH|NOT_FOUND|BLOCKED|NO_INDEX,
    #  matched_work: {openalex_id, doi, title, year, authors, venue} | None,
    #  field_checks: {title: ok|mismatch|unknown, authors: ..., year: ..., venue: ...},
    #  evidence: {identifier_used, source: "openalex"|"crossref"|"arxiv"}}
    #
    # 标识符抽取顺序：data.verified_identifier / data.doi / url 中的 arXiv / doi.org DOI
    # 无标识符 → 用 title 搜索 OpenAlex（top result 需标题归一化相等）
    # 非学术文献（w3.org / docs.python.org / intel.com / isbn 手册）→ NO_INDEX，
    # 不算失败，也不算通过（报告里单列）

discover_missing(lits: list[dict], fetch: Fetcher, queries: list[str]) -> dict
    # 1. 种子 = 可解析到 OpenAlex work 的 LIT（>=10 条）
    # 2. 每个种子：referenced_works（backward）+ cited_by（forward，取前 N=25 按被引数）
    # 3. 关键词检索：每个 scope/主题短语各取前 10
    # 4. 已有集合 = 按 DOI + 归一化标题排除
    # 5. 候选打分 = 与库内已有 LIT 的引文连接数（双向），排序取前 20
    # 输出：{candidates: [{openalex_id, title, year, doi, reason, score}], seed_count, ...}

run_online(api_key: str | None) -> dict
    # 汇总成 lit-audit-report.json 的 schema
```

CLI：

```
python3 scripts/kb/lit_audit.py                # 在线跑（需要 pyalex；key 从 env 读）
python3 scripts/kb/lit_audit.py --check        # 只跑 verify（不跑雪球，省 credits）
python3 scripts/kb/lit_audit.py --offline-replay fixture.json   # 不联网，用 fixture 走完整逻辑
python3 scripts/kb/audit.py --online           # 离线 D1–D6 + 调 lit_audit（子进程）并入报告
python3 scripts/kb/audit.py --record           # 审计后追加一行 audit-history.jsonl
```

### 5.2 判定语义（诚实分类）

| verdict | 含义 |
|---|---|
| `VERIFIED` | 索引里有记录，且 title 归一化相等；作者姓氏/年份若库里给出则相符（或索引缺该字段） |
| `METADATA_MISMATCH` | 记录存在但字段冲突（年份差 >1、作者姓氏零重叠、标题相近但不相等） |
| `NOT_FOUND` | 索引正常响应，查不到任何相近记录 |
| `BLOCKED` | 网络失败/429/超时/无 pyalex——**不是**伪造证据 |
| `BAD_KEY` | key 被拒（HTTP 403 / invalid api key）——操作性问题，不是论文问题；应在重跑前修 key |
| `NO_INDEX` | 非学术文献（官方文档/手册/ISBN 书），不适用学术索引核验 |

### 5.3 D5/D8 与人工裁决

- `discover_missing` 的候选只进 `lit-audit-report.json` 的 `candidates`，并在 `audit-report.json` 中作为 D8 `INFO`（`lit-candidate`）展示。
- 候选是否入库、以什么 id 入库，由所有者裁决（K58 §5）。
- K58 §4 的基线清单（13 条）保持冻结；D8 不自动改它。

### 5.4 离线层补洞（D1/D2/D6 与单源）

- **表一致性元检查（D3，不新增 HARD 覆盖）**：`validate.py` 已对 37/37 类型强制 `ontology.json` 的 `types[*].required`（errors，exit 1）；`audit.py` 的 `REQUIRED_FIELDS` 只是其中 10 类的严重级细分（legacy 字段降 WARN），这是 K58 §3 的设计。框架改为**元检查**：ontology.json `required`、validate.py 实际强制、K58 §3 表格三方一致（如有 K58 §3 列了但 ontology 没有的字段 / ontology required 未被 validate 强制的，→ WARN `table-drift`）；不把 27 个未列类型塞进 audit 的 HARD。
- **D2 未覆盖对**：对每个 `relation → to_type` 观测对，若不在 `RANGE` 表内 → `INFO range-table-uncovered`（不自动加入 RANGE）。
- **D6 README 计数**：解析 `README.md` 的 `**N 实体 / M 关系 /` 与本次 build 实数比对，不一致 → `WARN readme-count`。
- **D6 verify_citations**：离线 `audit.py` 不联网；在线腿 `lit_audit --check` 跑 `verify_citations.py` 并把其 `NOT_FOUND` 并入在线报告（K58 v2 改写 D4 描述：离线查 VERIFIED 元数据，在线跑 standing gate）。
- **历史趋势**：`audit.py --record` 追加一行 `{date, git_head, counts:{entities,relations}, summary:{HARD,WARN,INFO}, by_dim:{...}}` 到 `kb/generated/audit-history.jsonl`。

## 6. 验收（可测）

1. `python3 scripts/kb/audit.py`（离线）仍秒级、exit 0、无新增 HARD；新检查按预期输出。
2. `python3 scripts/kb/test_gates.py` 17/17 仍绿；`python3 scripts/kb/test_audit_gates.py` 新测试全绿（fixture 驱动、无网络）：覆盖 5 种 verdict、标识符抽取（arXiv/DOI/URL/无标识符）、候选去重与排序、README 计数不符注入被抓、必填字段派生不漂移。
3. 在线实跑一次：`OPENALEX_API_KEY=… python3 scripts/kb/lit_audit.py` 产出 `kb/generated/lit-audit-report.json`，34 条 LIT 全部有 verdict；候选清单非空或有明确「无新候选」结论。
4. 无 pyalex 时离线路径不受影响；在线路径给清晰错误（exit 2），不 traceback。
5. 报告不含 key、不含绝对时间；`audit-history.jsonl` 每行带日期。

## 7. 风险

- OpenAlex 无 key 每天 100 credits/IP；有 key 100k/day（用户已提供，走 env）。全量 verify 约 20–35 次调用，雪球另 ~50–100 次。
- 作者字段历史上出现过错（已修）；在线核验应能把它们抓出来。Merge 后幸存记录的 authors 已是正确版本。
- 标题归一化匹配的假阳性：要求归一化 key 完全相等，作者姓氏重叠 ≥1 才判 VERIFIED；否则 METADATA_MISMATCH。
- 网络调用使测试不可靠 → 测试全部用 fixture replay；在线只做人工触发。

## 8. 留给 builder 的决定

- `lit_audit.py` 内部函数拆分与类型别名（`Fetcher = Callable[[str], dict | None]`）。
- fixture JSON 的 schema 细节（在 `docs/plans/` 里定）。
- 候选排序的具体权重（可先用连接数，简单优先）。
- `audit-history.jsonl` 的字段命名。

## 9. Builder-check 裁决（设计定稿）

1. **D7 退出码**：`lit_audit.py` 退出 0 当全部为 `VERIFIED / NO_INDEX / BLOCKED`；有 `METADATA_MISMATCH` 或 `NOT_FOUND` → 退出 1（可疑、需人工看）；`BAD_KEY` → 退出 2（操作性错误）。`BLOCKED` 不算失败。`audit.py --online` 把在线 findings 并成 `WARN`（`lit-metadata-mismatch` / `lit-not-found`）与 `INFO`（`lit-blocked` / `lit-no-index` / `lit-candidate`），其退出码仍只看 HARD（与 v1 兼容）。K58 v2 修复纪律：METADATA_MISMATCH/NOT_FOUND 进 backlog 人工裁决；不得因 BLOCKED 判伪造。
2. **pyalex 安装**：装进当前 Python 环境（`python3 -m pip install pyalex`，pin `pyalex==0.21`，实测 dry-run 干净；K58 记录版本号）。pyalex 原生支持 `pyalex.config.api_key = os.environ["OPENALEX_API_KEY"]`。缺失时 `lit_audit.py` 打印 `pyalex not installed: python3 -m pip install pyalex` 并退出 2；离线路径完全不用它。`BAD_KEY`（403）→ 退出 2 并提示检查 key，不写 verdict 为 BLOCKED。
3. **D8 查询集**：冻结在 `lit_audit.py` 的 `DISCOVERY_QUERIES`（英文短语，对应 K58 §4 的主题：PPO/reproducibility/parallel RL/sim-to-real/domain randomization/time limits/reward shaping/MuJoCo）；K58 v2 同步列出。D8 不自动改 K58 §4 基线表。
4. **verify_citations 并入**：`lit_audit.py --check` 额外 `subprocess` 调 `scripts/kb/verify_citations.py --json <tmp>`，映射 `NOT_FOUND → NOT_FOUND`、`UNVERIFIED_BLOCKED → BLOCKED`、`VERIFIED → VERIFIED`，结果放报告 `standing_gate` 节（不改 verify_citations.py 自身）。预算：verify_citations 17 条 × 1–2 次 fetch ≈ 20 次，全量在线总请求 ~60–100 次，有 key（100k/day）无压力；无 key 时 `--check` 只跑 pyalex 核验（34 LIT 无 key 时单实体 0 credits / title 搜索 1 credit），雪球腿需 key 或 credits。
5. **字段缺失/非原子值**：只比对存在且可解析的字段。年份从 `published_at` 取首个 4 位年份（`"as stated in the citation"` → `unknown`）；`authors` 缺失 → `unknown`；`unknown` 不惩罚 verdict（只按 title 判），但在报告 `coverage` 节单列可核对字段数。D8 种子 = 能解析出 DOI/arXiv/OpenAlex id 的任意 LIT（不要求 authors/year 存在）。
