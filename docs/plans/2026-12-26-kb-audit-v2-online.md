# KB Audit v2 — 在线文献核验与漏论文探测 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 K58 v1 离线审计（D1–D6）之上增加可定期运行的在线文献核验（D7）与漏论文引文雪球探测（D8），并补上 v1 自称有但代码缺失的检查。

**Architecture:** 保留 `scripts/kb/audit.py` 离线 stdlib 通道（D1–D6 + 新补洞），新增 `scripts/kb/lit_audit.py` 在线通道（可选 pyalex；`Fetcher` 可注入以便离线单测），以及 `scripts/kb/test_audit_gates.py` 离线测试。`audit.py --online` 用子进程调用 `lit_audit.py` 并把 findings 并入 `audit-report.json`。

**Tech Stack:** Python 3.13 stdlib（离线）+ `pyalex`（在线可选，MIT，0.21）；历史趋势追加 JSONL。

**Spec:** `docs/specs/2026-12-26-kb-audit-v2-online-design.md`

## Global Constraints

- 离线路径（`audit.py`、`validate.py`、`test_gates.py`、`test_audit_gates.py`）**stdlib-only、零网络**。
- `pyalex` 导入失败：`lit_audit.py` 打印 `pyalex not installed: python3 -m pip install pyalex` 并退出 2。
- OpenAlex key 只从环境变量 `OPENALEX_API_KEY` 读；**绝不出现在任何仓库文件或报告里**。
- 网络失败 ≠ 伪造：`BLOCKED` 绝不计为 `NOT_FOUND`。
- 报告确定性：同一输入同一 JSON（无时间戳、排序稳定）；时间/日期只进 `audit-history.jsonl`。
- 不自动修改 `kb/data/*.jsonl`、不自动改 K58 §4 基线表、不触碰他人未提交文件。
- `python3 scripts/kb/test_gates.py` 现有 17 条必须保持全绿。

## Review Focus

1. **Key 泄漏**：环境变量 key 出现在 CLI 输出、错误消息或报告 JSON —— 期望：所有输出路径都脱敏（只出现 "key set"/"key absent"）。
2. **网络失败被误判为伪造**：fetch 抛异常/超时/429 → 必须是 `BLOCKED`，不得落到 `NOT_FOUND` —— 期望：test fixture 覆盖。
3. **非学术 LIT（w3.org、docs.python.org、intel.com、isbn 手册）**被送进索引查询导致假 `NOT_FOUND` —— 期望：先分类为 `NO_INDEX`，不扣分。
4. **标题归一化的假阳性/假阴性**：标点/大小写/标点差异应匹配；前缀包含（fabrication shape）不应判 VERIFIED —— 期望：测试钉住两例。
5. **determinism**：两次同输入运行字节相同；候选排序稳定 —— 期望：测试断言。

---

### Task 1: 离线层补洞（audit.py：D3 表一致性元检查、D2 未覆盖对、README 计数、--record）

**Review:** per-task — persisted format (audit-history.jsonl schema)

**Files:**
- Modify: `scripts/kb/audit.py`
- Test: `scripts/kb/test_audit_gates.py`

**Interfaces:**
- Consumes: `kb/ontology/ontology.json` 的 `types[*].required`；`README.md` 的 `**N 实体 / M 关系 /`。
- Produces: `audit.py` 输出 `kb/generated/audit-report.json`（schema 保持 `audit-0.1.0`，findings 可新增 `code`）；`--record` 追加一行到 `kb/generated/audit-history.jsonl`，字段 `{"date": "YYYY-MM-DD", "git_head": str, "entities": int, "relations": int, "HARD": int, "WARN": int, "INFO": int, "by_dim": {"D1": {...}, ...}}`。

- [ ] **Step 1: 写失败测试** `scripts/kb/test_audit_gates.py`

```python
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]

def _run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)

def test_table_consistency_meta_check():
    # ontology.json required vs validate.py enforcement vs K58 s3 table: no drift finding on clean repo
    r = _run([sys.executable, str(ROOT / "scripts/kb/audit.py")])
    rep = json.loads((ROOT / "kb/generated/audit-report.json").read_text())
    assert not any(f.get("code") == "table-drift" for f in rep["findings"])
    # inject drift: add a required field to an ontology type that validate.py never checks -> finding appears
    ...

def test_readme_count_mismatch_is_warn():
    # copy repo kb+scripts+README into tmp, corrupt README count, run audit
    ...
    assert "readme-count" in report and any(f["severity"] == "WARN" for f in report["findings"] if f["code"] == "readme-count")
```

（测试用 tmp 副本 + 相对 ROOT 覆盖或环境变量 `KB_ROOT`，实现时把 `ROOT` 做成可覆盖：`ROOT = Path(os.environ.get("KB_ROOT") or Path(__file__).resolve().parents[2])`。）

- [ ] **Step 2: 跑测试确认失败**：`python3 -m pytest scripts/kb/test_audit_gates.py -q` → 失败（`REQUIRED_FIELDS` 缺类型、无 `readme-count` code）。
- [ ] **Step 3: 实现**
  - **D3 表一致性元检查**（不把 27 个未列类型塞进 HARD）：现有 `REQUIRED_FIELDS` 保持 10 类的严重级细分（legacy 字段 WARN 规则不变）；新增元检查确认 ontology.json `types[*].required`、`validate.py` 的实际强制（它已覆盖 37/37 类型）、K58 §3 表格三方一致；不一致 → `WARN table-drift`（在 tmp 副本注入字段漂移，测试断言抓到）。
  - D2：收集观测到的 `(relation, to_type)`，不在 `RANGE.get(rel, set())` 内的 → `INFO range-table-uncovered`。
  - D6：解析 `README.md` 正则 `\*\*(\d+) 实体 / (\d+) 关系`，与 `len(ents)/len(rels)` 不符 → `WARN readme-count`。
  - `main()` 加 `--record`：审计后追加 JSON 行到 `kb/generated/audit-history.jsonl`（`date` 用 `datetime.date.today().isoformat()`）。
  - `ROOT` 支持 `KB_ROOT` 环境变量（测试用）。
- [ ] **Step 4: 跑测试**：`python3 -m pytest scripts/kb/test_audit_gates.py -q` → PASS；`python3 scripts/kb/audit.py` → exit 0、无新 HARD；`python3 scripts/kb/test_gates.py` → 17/17。
- [ ] **Step 5: Commit**：`git add scripts/kb/audit.py scripts/kb/test_audit_gates.py && git commit -m "kb-audit: single-source required fields, D2 coverage, README count check, --record history"`

---

### Task 2: lit_audit.py 核验核心（verify_lit + Fetcher 注入 + 判定）

**Files:**
- Create: `scripts/kb/lit_audit.py`
- Test: `scripts/kb/test_audit_gates.py`（追加测试）

**Interfaces:**
- Produces:
  - `extract_identifier(rec: dict) -> dict | None`：返回 `{"kind": "doi"|"arxiv"|"title", "value": str}`；从 `data.verified_identifier`（可能含 `doi:`/`arXiv:`/`doi:...; arXiv:...` 多值）、`data.doi`、`data.url`（`arxiv.org/abs/<id>`、`doi.org/<doi>`）依次抽取；否则用 title。
  - `is_non_academic(rec: dict) -> bool`：url 域名在 `NON_ACADEMIC_HOSTS`（w3.org, docs.python.org, intel.com, isbn:, people.eecs.berkeley.edu …见实现）或标识符以 `isbn:` 开头。
  - `Fetcher = Callable[[str, str], dict | None]`：`fetch(kind, value)`，`kind ∈ {"doi","arxiv","title","work"}`；返回 `{"openalex_id","doi","title","year","authors":[...],"venue"}` 或 `None`（not found）；抛异常 = 网络失败。
  - `verify_lit(rec: dict, fetch: Fetcher) -> dict`：输出 `{id, verdict, matched_work, field_checks: {title, authors, year, venue}, evidence: {identifier_used, source}}`。
  - `matches_title(a: str, b: str) -> bool`：归一化（小写、去非字母数字）后**完全相等**；防止「包含即通过」的伪造形状。
  - `author_overlap(expected: list[str], got: list[str]) -> bool | None`：姓氏集合有交集；任一为空返回 `None`（unknown）。
- 判定：`is_non_academic → NO_INDEX`；fetch 抛异常 → `BLOCKED`；`None` → `NOT_FOUND`；标题不等且不近似 → `METADATA_MISMATCH`（`title` mismatch）；标题相等但 year 差>1 或 作者零重叠 → `METADATA_MISMATCH`；否则 `VERIFIED`。

- [ ] **Step 1: 写失败测试**（fixture 驱动，无网络）：构造 6 条 rec + stub fetcher，断言 6 种 verdict（含 BAD_KEY）；断言 `extract_identifier` 对 arXiv URL / doi.org URL / `doi:...; arXiv:...` 多值 / 无标识符 的输出；断言 `matches_title` 正例与「包含」反例；断言 `author_overlap` 空集 → None。
- [ ] **Step 2: 跑测试确认失败**：`python3 -m pytest scripts/kb/test_audit_gates.py -q -k verify_lit` → 失败。
- [ ] **Step 3: 实现 `scripts/kb/lit_audit.py` 的核验部分**：stdlib imports + 可选 `import pyalex`（仅 `PyalexFetcher` 类内延迟导入）；`verify_all(lits, fetch) -> list[dict]`；`build_report(...) -> dict`（确定性排序）。
- [ ] **Step 4: 跑测试**：PASS。
- [ ] **Step 5: Commit**：`git add scripts/kb/lit_audit.py scripts/kb/test_audit_gates.py && git commit -m "kb-audit: D7 literature verification core (verdict taxonomy, identifier extraction, injected fetcher)"`

---

### Task 3: D8 漏论文探测（discover_missing + DISCOVERY_QUERIES + 候选排序）

**Files:**
- Create/Modify: `scripts/kb/lit_audit.py`
- Test: `scripts/kb/test_audit_gates.py`

**Interfaces:**
- Produces:
  - `DISCOVERY_QUERIES: list[str]`（英文短语，对应 K58 §4 主题：7–10 条）。
  - `normalize_title(s: str) -> str`；`normalize_doi(s: str) -> str`（去 `https://doi.org/` 前缀、小写）。
  - `discover_missing(lits: list[dict], fetch, queries=DISCOVERY_QUERIES, max_forward=50, max_per_query=10, max_candidates=20) -> dict`：
    - backward = 单条 work 响应自带的 `referenced_works`（免费，无额外分页）；forward = 每种子一次 `filter=cites:<id>&per-page=50&sort=cited_by_count:desc` 取前 50；查询每条取前 10；候选总分排序取前 20。返回 `{"seed_count": int, "candidates": [{"openalex_id","title","year","doi","reason","score"}], "queries": list}`；去重用 `normalize_doi` + `normalize_title`；排序 `(-score, title)` 确定性。
  - 候选 `score` = 与库内已有 LIT 的引文连接数（双向）+ 命中查询数（实现可简单加权）。

- [ ] **Step 1: 写失败测试**：stub fetch 返回 2 条种子 work（含 referenced_works/cited_by 指向一个库外 work）、1 条查询结果；断言候选只含库外 work、去重、排序稳定、`seed_count` 正确。
- [ ] **Step 2: 跑测试确认失败**。
- [ ] **Step 3: 实现 `discover_missing`、`DISCOVERY_QUERIES`、归一化函数**。
- [ ] **Step 4: 跑测试**：PASS；同输入两次运行结果 `==`。
- [ ] **Step 5: Commit**：`git commit -m "kb-audit: D8 missing-paper discovery (citation snowball + query search, dedupe, deterministic ranking)"`

---

### Task 4: CLI + PyalexFetcher + verify_citations 并入 + 离线 replay 模式

**Review:** per-task — security (credential handling: key never printed or written)

**Files:**
- Modify: `scripts/kb/lit_audit.py`
- Test: `scripts/kb/test_audit_gates.py`

**Interfaces:**
- CLI：`python3 scripts/kb/lit_audit.py [--check] [--offline-replay PATH] [--json PATH] [--no-snowball]`。
  - 无 `--offline-replay` 时延迟 `import pyalex`；失败 → 打印 `pyalex not installed: python3 -m pip install pyalex` 到 stderr，`sys.exit(2)`。
  - key：`os.environ.get("OPENALEX_API_KEY")`（可选回退 600 权限 `~/.config/duckbench-rir/openalex_key`，仓外）；设置 `pyalex.config.api_key = key`。绝不打印 key；报告/缓存不含 key；测试断言 key 值不出现在输出与报告。
  - `PyalexFetcher`：`doi` → `Works()[f"https://doi.org/{doi}"]`；`arxiv` → `Works().filter(doi=f"10.48550/arXiv.{id}").get()` 或 OpenAlex `filter=ids.pmid` 不对——用 `search` 回退（实现时按 OpenAlex 可用端点：`Works().filter(doi=...)` / `Works().search(title)`）；`title` → `Works().search(title, per-page=3)` 取 top。
  - `--check`：跑 verify_all + 调 `verify_citations.py --json <tmp>`（子进程），映射 `VERIFIED/NOT_FOUND/UNVERIFIED_BLOCKED→BLOCKED`，放报告 `standing_gate` 节；不跑雪球。
  - 退出码：有 `METADATA_MISMATCH` 或 `NOT_FOUND` → 1；否则 0（`BLOCKED`/`NO_INDEX` 不算失败）。
  - `--offline-replay fixture.json`：不导入 pyalex、不联网；fixture 提供 `{lits: [...], transport_responses: {url_or_key: {status, body}}} `，用 `StubTransport`（同 transport callable）走完整流程写 `kb/generated/lit-audit-report.json`（或 `--json` 指定路径）。
  - 启动时用一次 list 查询验证 key（`meta.notice` 含 budget 提示 / 403 → `BAD_KEY` 退出 2，而不是把 34 条全标 BLOCKED）。
- [ ] **Step 1: 写失败测试**：`test_offline_replay_end_to_end`（用 tmp 副本 + 小 fixture，断言报告 schema、退出码、无 key 泄漏）；`test_cli_missing_pyalex_exit2`（`subprocess` 传 `PYTHONPATH` 屏蔽 pyalex 或 `--simulate-no-pyalex` 标志——实现用环境变量 `LIT_AUDIT_FORCE_NO_PYALEX=1` 便于测试）。
- [ ] **Step 2: 跑测试确认失败**。
- [ ] **Step 3: 实现 CLI + PyalexFetcher + standing_gate 子进程调用 + replay**。
- [ ] **Step 4: 跑测试 + `python3 scripts/kb/lit_audit.py --offline-replay <fixture>` 实跑**：PASS，报告写出。
- [ ] **Step 5: Commit**：`git commit -m "kb-audit: lit_audit CLI (pyalex fetcher, standing-gate merge, offline replay, exit codes)"`

---

### Task 5: audit.py --online 集成 + K58 v2 文档 + README 更新

**Review:** per-task — persisted format (audit-report.json D7 findings schema)

**Files:**
- Modify: `scripts/kb/audit.py`, `kb/K58-audit-protocol.md`, `README.md`
- Test: `scripts/kb/test_audit_gates.py`

**Interfaces:**
- `audit.py --online`：subprocess `lit_audit.py --json kb/generated/lit-audit-report.json`；若返回非 0/2 且报告存在 → 读取报告，把 `METADATA_MISMATCH`/`NOT_FOUND` 作为 `WARN` findings（dim D7），`BLOCKED`/`NO_INDEX`/`candidates` 作为 `INFO`（dim D7/D8）；`lit_audit` 退出 2（无 pyalex）→ 记 `INFO lit-audit-skipped`。`audit.py` 退出码仍只看 HARD。
- K58 v2：加 §6 D7/D8 定义、§7 在线运行方式（`python3 -m pip install pyalex==0.21`、key 只读 env `OPENALEX_API_KEY` 或仓外 600 文件、`BAD_KEY` 判定）、§8 DISCOVERY_QUERIES 与雪球上限（forward 前 50 / 查询前 10 / 候选前 20）、D3 表一致性元检查、更新 D4 描述（离线/在线分工）、修复纪律补 D7 裁决。
- README：知识账本一段加一行在线审计命令（提到 `docs/specs/…` 与 `docs/plans/…`）。
- [ ] **Step 1: 写失败测试**：`test_audit_online_merges_d7_findings`（用 replay fixture 让 lit_audit 子进程产出报告，断言 audit-report.json 有 D7 findings）；`test_audit_online_skips_cleanly_without_pyalex`。
- [ ] **Step 2: 跑测试确认失败**。
- [ ] **Step 3: 实现 `--online` + 更新 K58/README**。
- [ ] **Step 4: 全套验证**：`audit.py`（离线）exit 0 + 无新 HARD；`audit.py --online`（离线 replay 路径或实跑联网）落报告；`test_gates.py` 17/17；`test_audit_gates.py` 全绿；`python3 -m pytest scripts/kb/test_audit_gates.py -q`。
- [ ] **Step 5: Commit**：`git commit -m "kb-audit: wire --online D7/D8 into audit.py, K58 v2 protocol, README"`

---

### Task 6: 在线实跑一次（人工触发，产出真实报告）

- [ ] **Step 1:** `python3 -m pip install pyalex`（用户环境）。
- [ ] **Step 2:** `OPENALEX_API_KEY=… python3 scripts/kb/lit_audit.py --json kb/generated/lit-audit-report.json`（key 从环境变量，不落盘）。
- [ ] **Step 3:** 审查报告：34 条 LIT 全部有 verdict；检查 `METADATA_MISMATCH`/`NOT_FOUND` 条目（预期 7 条 `lit-unverified` 与历史字段冲突会被标出）；候选清单写进 `kb/generated/lit-audit-report.json`。
- [ ] **Step 4:** `python3 scripts/kb/audit.py --online --record`（追加 audit-history 行），`git add kb/generated/lit-audit-report.json kb/generated/audit-history.jsonl` + commit。
- [ ] **Step 5:** 把候选与 mismatch 整理成给 owner 的 backlog（不自动改 KB 数据）。
