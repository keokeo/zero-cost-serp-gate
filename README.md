# zero-cost-serp-gate

**Zero-Cost US Google SERP Validation Gate & Expired-Domain Autopsy Toolkit**  
**$0 出海选词排雷、美区 Google SERP 终审与 RDAP + Wayback 老米验尸工具包**

[![License: MIT](https://img.shields.io/badge/License-MIT-181715.svg)](LICENSE)

> **Zero Paid API Keys · Zero Third-Party Python Dependencies · Offline Single-File HTML Scorecard**  
> **零付费 API Key · 零第三方 Python 依赖 · 单文件离线可双击运行的 HTML 评分卡**

**Language / 语言:** [English](#english) · [中文](#中文)

---

<a id="english"></a>

## English

### Why This Exists

When validating English micro-tool or utility-site keywords, indie builders routinely fall into three costly traps:

1. **Trusting Bing or scraped keyword lists without checking real US Google Top-10 results** (`hl=en&gl=us&pws=0`), only to launch into a SERP locked by high-authority incumbents or cannibalized by AI Overviews / zero-click answer boxes.
2. **Mistaking an expired-domain reregistration for a "brand-new small site"** — a domain with a recent RDAP registration year may actually have years of prior Wayback Machine history and legacy backlinks.
3. **Registering domains and writing code before running a compliance & real-SERP gate.**

`zero-cost-serp-gate` packages a complete **$0 pre-build validation gate** into three lightweight, MIT-licensed components:

- **Offline Single-File HTML Scorecard (`demo/serp-gate-scorecard.html`)**: Opens instantaneously offline via `file://` with a strict Content-Security-Policy (`default-src 'none'`, zero external requests, zero trackers). Enforces a hard foolproof lock (`HOLD — Do Not Buy Domain` until US unpersonalized Google Top-10 verification is checked), automatically resets stale gates when you edit the keyword or domain, ships with 2 public rejected examples (`ai code security scanner` and `wcagcompliancecheck.com`), includes a 3-item above-the-fold retention checklist, and exports a clean Markdown audit report.
- **Zero-Dependency Domain Autopsy CLI (`scripts/domain_autopsy.py`)**: Pure Python 3 standard library CLI that concurrently queries RDAP (`rdap.org`) and the Wayback Machine CDX API (`web.archive.org`) to compare registration age against earliest archive snapshots and flag `SUSPECTED_EXPIRED_DOMAIN_REREG`.
- **Universal Agent Skill (`SKILL.md`)**: Ready-to-use 4-stage workflow (Bing Webmaster Tools free discovery -> strip 3 Bing Top-10 illusions -> 3 hard final gates -> 3 above-the-fold retention rules) compatible with Claude Code, Codex, Cursor, and Antigravity.

### Repository Structure

```text
zero-cost-serp-gate/
├── demo/
│   └── serp-gate-scorecard.html   # Offline single-file US SERP scorecard (Strict CSP, 0 network calls)
├── scripts/
│   └── domain_autopsy.py          # Python 3 stdlib-only RDAP + Wayback domain autopsy CLI
├── SKILL.md                       # Universal $0 keyword screening & US SERP gate Agent Skill
├── README.md                      # Bilingual documentation (English + 中文)
├── LICENSE                        # MIT License
└── .gitignore
```

### Offline HTML Scorecard

Double-click [`demo/serp-gate-scorecard.html`](demo/serp-gate-scorecard.html) in any modern browser (works completely offline over `file://`):

- **Zero-Cost Direct Links**: Enter an English keyword and an optional competitor/candidate domain (only `http://`, `https://`, or bare domains are accepted; paths/ports/`www.` are normalized automatically) to generate clickable and copyable links for US unpersonalized Google (`hl=en&gl=us&pws=0`), Wayback Machine, and RDAP.
- **Three-Gate Scorecard & Hard Lock**: Unless you explicitly check *"US unpersonalized Google Top-10 verified"*, both top and bottom verdict banners remain locked on yellow **`HOLD — Do Not Buy Domain`**. Editing the keyword automatically resets Gate 1/2 and re-engages the lock; editing the domain automatically clears Gate 3 autopsy state so prior verdicts never leak onto a new candidate.
- **5-Second Public Rejected Demos**: Load `ai code security scanner` (giant-locked enterprise SERP -> `REJECT`) or `wcagcompliancecheck.com` (RDAP 2025 vs Wayback 2019 expired-domain reregistration -> `REJECT`) in one click.
- **Retention Checklist & Markdown Export**: Verify the 3 above-the-fold retention rules for beginner utility sites and copy or download the full `.md` scorecard locally.

### 3-Step CLI Quickstart

Requires only **Python 3.10+** (no `pip install`, no API keys):

```bash
# Step 1: Quick single-domain autopsy (readable terminal summary)
python3 scripts/domain_autopsy.py --domain example.com

# Step 2: Concurrent multi-domain autopsy as a Markdown table
python3 scripts/domain_autopsy.py --domain example.com --domain iana.org --markdown

# Step 3: Batch-audit domains from a text file and export standard JSON
printf "example.com\niana.org\n" > domains.txt && python3 scripts/domain_autopsy.py --input domains.txt --json
```

#### CLI Options

| Flag | Description |
| --- | --- |
| `domains...` / `--domain <host>` | One or more bare domains or `http://` / `https://` URLs (other schemes like `file://`, `ftp://`, `javascript:` are rejected as `INVALID_DOMAIN`) |
| `--input <file>` | Read domains line-by-line from a text file (blank lines and `#` comments ignored) |
| `--json` / `--markdown` | Output a JSON array or Markdown table (default: human-readable terminal summary) |
| `--timeout <sec>` | Per-request HTTP timeout in seconds (default: `10.0`) |
| `--workers <n>` | Maximum concurrent worker threads (default: `4`) |
| `--rdap-base <url>` / `--wayback-base <url>` | Custom RDAP / Wayback CDX base URLs (`http://` and `https://` only, useful for local mock testing) |

#### Autopsy Status Codes

- `SUSPECTED_EXPIRED_DOMAIN_REREG`: `rdap_registration_year - wayback_earliest_year >= 1` — Wayback history predates RDAP registration, indicating a likely expired-domain reregistration.
- `CLEAN_CONSISTENT`: Earliest Wayback snapshot year `>=` RDAP registration year — domain age is consistent.
- `NO_WAYBACK_ARCHIVE`: Valid RDAP registration with no Wayback snapshots since 1996.
- `INVALID_DOMAIN`: Malformed domain syntax or disallowed URL scheme (anything other than `http://`, `https://`, or bare host).
- `RDAP_NOT_FOUND` / `RDAP_ERROR` / `WAYBACK_ERROR`: Upstream 404, HTTP failure, timeout, or invalid JSON recorded cleanly in `errors` without crashing the batch.

### Using as an Agent Skill

Copy [`SKILL.md`](SKILL.md) and [`scripts/domain_autopsy.py`](scripts/domain_autopsy.py) into your coding agent's skills directory (compatible with Claude Code, Codex, Cursor, and Antigravity):

```bash
mkdir -p .agents/skills/zero-cost-serp-gate/scripts
cp SKILL.md .agents/skills/zero-cost-serp-gate/SKILL.md
cp scripts/domain_autopsy.py .agents/skills/zero-cost-serp-gate/scripts/domain_autopsy.py
```

---

<a id="中文"></a>

## 中文

### 为什么做这个工具

很多独立开发者在调研英文工具站关键词时，容易踩中三个昂贵的坑：

1. **只看 Bing 或抓取榜单的 Top 10**，未实核**美区无个性化 Google 前 10**（`hl=en&gl=us&pws=0`），上线后才发现早被权威老站或 AI Overview 零点击答案框焊死；
2. **把过期老米重注误认成「真实新站」**：看到排在前面的「小站」RDAP 注册时间很近，以为新站好打，实际它在 Wayback Machine 上早有多年历史存档与老外链；
3. **还没完成合规排雷与真实 SERP 核验就冲动买域名、写代码**。

`zero-cost-serp-gate` 把整套 **$0 零成本排雷门禁** 沉淀为 3 个轻量 MIT 开源件：

- **单文件离线 HTML 评分卡（`demo/serp-gate-scorecard.html`）**：断网双击 `file://` 秒开，内置严格 CSP（`default-src 'none'`，0 外部请求、0 统计脚本）、三道硬门禁防呆锁（未勾选美区 Google 前 10 实核强制锁定黄灯 `HOLD`；修改关键词自动重置门禁一/二回落硬锁，修改域名自动清空门禁三验尸状态）、2 个纯公开淘汰反例一键演示、首屏防流失 3 条自查清单，以及 Markdown 评估单导出；
- **纯标准库老米验尸 CLI（`scripts/domain_autopsy.py`）**：仅用 Python 3 标准库并发查询 RDAP 与 Wayback Machine CDX，自动标出 `SUSPECTED_EXPIRED_DOMAIN_REREG`，并对非法协议（如 `file://`、`ftp://`、`javascript:`）返回明确 `INVALID_DOMAIN`；
- **通用 Agent Skill（`SKILL.md`）**：兼容 Claude Code / Codex / Cursor / Antigravity 的标准 4 阶段工作流。

### 离线评分卡使用

直接双击或在浏览器中打开 [`demo/serp-gate-scorecard.html`](demo/serp-gate-scorecard.html)（支持 `file://` 断网离线运行，零外部字体/CDN/统计脚本）：

- **一键直链区**：输入英文关键词与可选竞品域名（仅接受 `http://`、`https://` 或裸域名，自动清洗路径、端口与前导 `www.`），实时生成美区无个性化 Google（`hl=en&gl=us&pws=0`）、Wayback Machine、RDAP 三条公开直链；
- **硬防呆判定引擎与变更自动重置**：未勾选「已打开美区无痕/无个性化 Google 前 10 真实结果」前，顶部与底部结论牌**强制锁定黄灯 `HOLD — Do Not Buy Domain`**；手动修改候选关键词会自动重置 Gate 1/2 并重新锁定 `HOLD`，手动修改候选域名会自动清空 Gate 3 验尸结果，防止旧裁决串用；
- **5 秒反例体验**：内置 `ai code security scanner`（巨头焊死反例）与 `wcagcompliancecheck.com`（RDAP 2025 vs Wayback 2019 老米重注反例）两个公开反例一键载入；
- **首屏防流失自查 & 导出**：附带小白工具站首屏 3 条自查清单，支持一键复制与下载 `.md` 评估单。

### 3 步快速上手 CLI

仅需系统自带 **Python 3.10+**，无需 `pip install`，无需配置任何 API Key：

```bash
# Step 1: 单域名快速验尸（终端可读摘要）
python3 scripts/domain_autopsy.py --domain example.com

# Step 2: 多域名并发验尸并输出 Markdown 表格报告
python3 scripts/domain_autopsy.py --domain example.com --domain iana.org --markdown

# Step 3: 从文本文件批量验尸并导出标准 JSON
printf "example.com\niana.org\n" > domains.txt && python3 scripts/domain_autopsy.py --input domains.txt --json
```

#### CLI 常用参数

| 参数 | 说明 |
| --- | --- |
| `domains...` / `--domain <host>` | 一个或多个裸域名或 `http://` / `https://` URL（`file://`、`ftp://`、`javascript:` 等非 HTTP(S) 协议一律拒绝并返回 `INVALID_DOMAIN`） |
| `--input <file>` | 从文件按行读取域名（自动忽略空行与 `#` 注释） |
| `--json` / `--markdown` | 输出标准 JSON 数组或 Markdown 表格（默认输出可读终端摘要） |
| `--timeout <sec>` | 单次 HTTP 请求超时秒数（默认 `10.0`） |
| `--workers <n>` | 并发查询线程数（默认 `4`） |
| `--rdap-base <url>` / `--wayback-base <url>` | 自定义 RDAP / Wayback CDX 端点（仅允许 `http://` 与 `https://`，便于本地 Mock 测试） |

#### 验尸状态码说明

- `SUSPECTED_EXPIRED_DOMAIN_REREG`：`rdap_registration_year - wayback_earliest_year >= 1`，Wayback 最早存档早于 RDAP 注册年份，疑似过期老米重注；
- `CLEAN_CONSISTENT`：Wayback 最早存档年份 `>=` RDAP 注册年份，站龄吻合无异常；
- `NO_WAYBACK_ARCHIVE`：RDAP 注册有效且 Wayback 自 1996 年起无历史存档；
- `INVALID_DOMAIN`：域名格式非法或包含非 `http://`/`https://` 显式协议；
- `RDAP_NOT_FOUND` / `RDAP_ERROR` / `WAYBACK_ERROR`：上游接口 404、HTTP 异常或网络超时，CLI 自动容错记录错误字段而不崩溃。

### 作为 Agent Skill 使用

将本仓库中的 [`SKILL.md`](SKILL.md) 与 [`scripts/domain_autopsy.py`](scripts/domain_autopsy.py) 复制到你的编程助手 Skills 目录（Claude Code / Codex / Cursor / Antigravity 均可直接识别标准 YAML Frontmatter）：

```bash
mkdir -p .agents/skills/zero-cost-serp-gate/scripts
cp SKILL.md .agents/skills/zero-cost-serp-gate/SKILL.md
cp scripts/domain_autopsy.py .agents/skills/zero-cost-serp-gate/scripts/domain_autopsy.py
```

---

## License

Released under the [MIT License](LICENSE).
