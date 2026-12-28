# zero-cost-serp-gate

**$0 出海选词排雷、美区 Google SERP 终审与 RDAP + Wayback 老米验尸工具包**  
**Zero-Cost US Google SERP Validation Gate & Expired-Domain Autopsy Toolkit**

[![License: MIT](https://img.shields.io/badge/License-MIT-181715.svg)](LICENSE)

> **零付费 API Key · 零第三方 Python 依赖 · 单文件离线可双击运行的 HTML 评分卡**  
> **Zero Paid API Keys · Zero Third-Party Python Dependencies · Offline Single-File HTML Scorecard**

---

## 为什么做这个工具 / Why This Exists

很多独立开发者在调研英文工具站关键词时，容易踩中三个昂贵的坑：
1. 只看 Bing 或某些抓取榜单的 Top 10，未核实**美区无个性化 Google 前 10**，上线后发现早被权威老站或 AI Overview 零点击答案框焊死；
2. 看到排在前面的「小站」注册时间很近，误以为新站好打，实际它是**过期老米重注**（RDAP 注册年份晚于 Wayback Machine 最早存档年份）；
3. 还没完成合规排雷与真实 SERP 核验就冲动买域名、写代码。

`zero-cost-serp-gate` 把整套 **$0 零成本排雷门禁** 沉淀为 3 个轻量开源件：
- **单文件离线 HTML 评分卡**（`demo/serp-gate-scorecard.html`）：断网双击 `file://` 秒开，内置严格 CSP、三道硬门禁防呆锁（未勾选美区 Google 前 10 实核强制锁定黄灯 `HOLD`）、2 个纯公开淘汰反例一键演示，以及 Markdown 评估单导出；
- **纯标准库老米验尸 CLI**（`scripts/domain_autopsy.py`）：仅用 Python 3 标准库并发查询 RDAP 与 Wayback Machine CDX，自动标出 `SUSPECTED_EXPIRED_DOMAIN_REREG`；
- **通用 Agent Skill**（`SKILL.md`）：兼容 Claude Code / Codex / Cursor / Antigravity 的标准 4 阶段工作流。

---

## 仓库结构 / Repository Structure

```text
zero-cost-serp-gate/
├── demo/
│   └── serp-gate-scorecard.html   # 单文件离线美区 SERP 评分卡（Strict CSP, 0 外部请求）
├── scripts/
│   └── domain_autopsy.py          # 纯 Python 3 标准库 RDAP + Wayback 老米验尸 CLI
├── SKILL.md                       # 通用 $0 选词排雷与美区 SERP 终审 Agent Skill
├── README.md                      # 中英双语说明文档
├── LICENSE                        # MIT License
└── .gitignore
```

---

## 离线评分卡使用 / Offline HTML Scorecard

直接双击或在浏览器中打开 [`demo/serp-gate-scorecard.html`](demo/serp-gate-scorecard.html)（支持 `file://` 断网离线运行，零外部字体/CDN/统计脚本）：

- **一键直链区**：输入英文关键词与可选竞品域名，实时生成美区无个性化 Google（`hl=en&gl=us&pws=0`）、Wayback Machine、RDAP 三条公开直链；
- **硬防呆判定引擎**：未勾选「已打开美区无痕/无个性化 Google 前 10 真实结果」前，顶部与底部结论牌**强制锁定黄灯 `HOLD — Do Not Buy Domain`**；
- **5 秒反例体验**：内置 `ai code security scanner`（巨头焊死反例）与 `wcagcompliancecheck.com`（RDAP/Wayback 年份差老米反例）两个公开反例一键载入；
- **首屏防流失自查 & 导出**：附带小白工具站首屏 3 条自查清单，支持一键复制与下载 `.md` 评估单。

---

## 3 步快速上手 CLI / 3-Step CLI Quickstart

仅需系统自带 **Python 3.10+**，无需 `pip install`，无需配置任何 API Key：

```bash
# Step 1: 单域名快速验尸（终端可读摘要）
python3 scripts/domain_autopsy.py --domain example.com

# Step 2: 多域名并发验尸并输出 Markdown 表格报告
python3 scripts/domain_autopsy.py --domain example.com --domain iana.org --markdown

# Step 3: 从文本文件批量验尸并导出标准 JSON
printf "example.com\niana.org\n" > domains.txt && python3 scripts/domain_autopsy.py --input domains.txt --json
```

### CLI 常用参数 / CLI Options

| 参数 / Flag | 说明 / Description |
| --- | --- |
| `domains...` / `--domain <host>` | 一个或多个域名或完整 URL（自动清洗协议、路径、端口与 `www.`） |
| `--input <file>` | 从文件按行读取域名（自动忽略空行与 `#` 注释） |
| `--json` / `--markdown` | 输出标准 JSON 数组或 Markdown 表格（默认输出可读终端摘要） |
| `--timeout <sec>` | 单次 HTTP 请求超时秒数（默认 `10.0`） |
| `--workers <n>` | 并发查询线程数（默认 `4`） |
| `--rdap-base <url>` / `--wayback-base <url>` | 自定义 RDAP / Wayback CDX 端点（仅允许 `http://` 与 `https://`，便于本地 Mock 测试） |

### 验尸状态码说明 / Autopsy Status Codes

- `SUSPECTED_EXPIRED_DOMAIN_REREG`：`rdap_registration_year - wayback_earliest_year >= 1`，Wayback 最早存档早于 RDAP 注册年份，疑似过期老米重注；
- `CLEAN_CONSISTENT`：Wayback 最早存档年份 `>=` RDAP 注册年份，站龄吻合无异常；
- `NO_WAYBACK_ARCHIVE`：RDAP 注册有效且 Wayback 自 1996 年起无历史存档；
- `RDAP_NOT_FOUND` / `RDAP_ERROR` / `WAYBACK_ERROR`：上游接口无记录或网络超时，CLI 自动容错记录错误字段而不崩溃。

---

## 作为 Agent Skill 使用 / Using as an Agent Skill

将本仓库中的 [`SKILL.md`](SKILL.md) 复制或链接到你的编程助手 Skills 目录（Claude Code / Codex / Cursor / Antigravity 均可直接识别标准 YAML Frontmatter）：

```bash
# Example: copy SKILL.md and scripts/ into a project or global skills folder
mkdir -p .agents/skills/zero-cost-serp-gate/scripts
cp SKILL.md .agents/skills/zero-cost-serp-gate/SKILL.md
cp scripts/domain_autopsy.py .agents/skills/zero-cost-serp-gate/scripts/domain_autopsy.py
```

---

## License

Released under the [MIT License](LICENSE).
