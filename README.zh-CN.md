# Zero-Cost SERP Gate

[English](./README.md) | **简体中文**

**一套 `$0` 零成本出海选词排雷、美区 Google SERP 终审门禁、RDAP + Wayback 老米验尸 CLI、100% 离线单文件 HTML 评分卡与通用 Agent Skill 工具包。**

---

## 为什么做这个工具

在为英文小工具或实用站点注册域名、动手写 MVP 代码之前，独立开发者常常会踩中三个代价高昂的坑：

1. **轻信 Bing 或抓取关键词榜单，却没实核真实的美区 Google 前 10 结果**（`hl=en&gl=us&pws=0`），上线后才发现 SERP 早已被高权重巨头焊死，或被 AI Overview 与零点击答案框截流殆尽；
2. **把过期老米重注误认成「全新小站」**——排在首页的竞品域名虽然 RDAP 注册年份很近，但在 Wayback Machine 上可能早有多年历史存档与残留外链；
3. **还没完成合规排雷与真实 SERP 门禁核验，就冲动买域名、写代码。**

`zero-cost-serp-gate` 将整套 **$0 建站前验证门禁** 沉淀为 3 个 MIT 开源轻量组件，**零付费 API Key**、**零第三方 Python 依赖**：

- **100% 离线单文件 HTML 评分卡（[`demo/serp-gate-scorecard.html`](./demo/serp-gate-scorecard.html)）**——通过 `file://` 本地秒开，内置严格内容安全策略（`default-src 'none'`，零外部请求、零统计脚本）；强制启用硬防呆锁（未勾选美区 Google 前 10 实核前始终锁定 `HOLD — Do Not Buy Domain`），编辑关键词或域名时自动重置过期门禁状态，内置 2 个公开淘汰反例一键演示，并支持导出干净的 Markdown 评估单。
- **零依赖老米验尸 CLI（[`scripts/domain_autopsy.py`](./scripts/domain_autopsy.py)）**——纯 Python 3.10+ 标准库命令行工具，并发查询 RDAP（`rdap.org`）与 Wayback Machine CDX API（`web.archive.org`），自动识别并标出 `SUSPECTED_EXPIRED_DOMAIN_REREG`。
- **通用 Agent Skill（[`SKILL.md`](./SKILL.md)）**——带标准 YAML Frontmatter 的 4 阶段开箱即用工作流，兼容 Claude Code、Codex、Cursor 与 Antigravity。

---

## 快速上手

```bash
git clone https://github.com/keokeo/zero-cost-serp-gate.git
cd zero-cost-serp-gate

# 1. 打开 100% 离线的单文件 HTML 评分卡
open demo/serp-gate-scorecard.html

# 2. 单域名快速 RDAP + Wayback 验尸（终端可读摘要）
python3 scripts/domain_autopsy.py --domain example.com

# 3. 多域名并发验尸并输出 Markdown 表格
python3 scripts/domain_autopsy.py --domain example.com --domain iana.org --markdown

# 4. 从文本文件批量验尸并导出标准 JSON
printf "example.com\niana.org\n" > domains.txt && python3 scripts/domain_autopsy.py --input domains.txt --json
```

> 在 Linux 上请使用 `xdg-open demo/serp-gate-scorecard.html`，在 Windows 上请使用 `start demo/serp-gate-scorecard.html`。CLI 仅需系统自带 **Python 3.10+**，无需 `pip install`，也无需配置任何 API Key。

### CLI 输出示例

Markdown 表格（`--markdown`）：

```markdown
| Domain | Status | RDAP Reg | RDAP Exp | Wayback Earliest | Gap (Y) | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `example.com` | `CLEAN_CONSISTENT` | 1995 | 2027 | 2002-01-20 | -7 | RDAP registered 1995 aligns with earliest Wayback snapshot (2002). |
| `iana.org` | `CLEAN_CONSISTENT` | 1995 | 2027 | 1997-12-10 | -2 | RDAP registered 1995 aligns with earliest Wayback snapshot (1997). |
```

默认终端可读摘要：

```text
[CLEAN_CONSISTENT] example.com | rdap=1995 | wayback=2002-01-20 gap=-7y
  -> RDAP registered 1995 aligns with earliest Wayback snapshot (2002).
```

---

## 三道门禁工作流与老米验尸

[`SKILL.md`](./SKILL.md) 中的完整方法论按 4 个连续阶段推进：

```text
[阶段 1] Bing Webmaster Tools 免费海选（en-US、Newly discovered、聚焦单页/独立微工具站）
     |
     v
[阶段 2] 剔除 Bing Top 10 三大假象（Bing != 美区 Google / UGC 聚合噪声 / 老米重注陷阱）
     |
     v
[阶段 3] 三道硬终审门禁
            - Gate 1：美区无个性化 Google 前 10 实核（hl=en&gl=us&pws=0）
            - Gate 2：法律与支付合规红线排雷
            - Gate 3：RDAP + Wayback 老米验尸（scripts/domain_autopsy.py）
     |
     v
[阶段 4] 若放行 GO -> 执行小白工具站首屏防流失 3 条准则
```

### 三道硬终审门禁

| 门禁 | 核查内容 | 通过条件 | 锁定 / 淘汰规则 |
| --- | --- | --- | --- |
| **Gate 1 — 美区 Google 前 10 实核** | 在无痕窗口打开美区无个性化搜索（`https://www.google.com/search?hl=en&gl=us&pws=0&q=<keyword>`），核对真实新站/弱站数量（`0`、`1-2`、`3+`）、AI Overview / 零点击截流程度（`none`、`partial`、`severe`）以及巨头焊死情况（`no`、`yes`） | 已完成实核、前 10 有 `1-2` 或 `3+` 个真实弱站/新站、非巨头焊死（`no`），且 AI Overview 为 `none` 或 `partial` | **硬防呆锁：** 未勾选实核前始终锁定 `HOLD — Do Not Buy Domain`；`giant_locked = yes` 或 `ai_overview = severe` 直接触发 `REJECT`。 |
| **Gate 2 — 法律与支付合规排雷** | 排查安全绕过、越狱、攻击利用、灰色爬虫、商标/版权侵权，以及高拒付/受限支付风控类目 | 零红线（`pass`） | 触碰任一红线立即触发 `REJECT`。 |
| **Gate 3 — RDAP + Wayback 老米验尸** | 对比 `rdap.org` 注册年份与 Wayback Machine CDX 自 1996 年起最早存档年份（`year_gap = rdap_registration_year - wayback_earliest_year`） | `CLEAN_CONSISTENT`（`year_gap <= 0`）或 `NO_WAYBACK_ARCHIVE` | `year_gap >= 1` 标记为 `SUSPECTED_EXPIRED_DOMAIN_REREG`。若前 10 无其他真实弱站（`0` 个）则触发 `REJECT`；否则保持 `HOLD` 直至复核完其余弱站。 |

### 最终决策矩阵

- **`HOLD — Do Not Buy Domain`**——尚未打开并勾选 Gate 1 美区 Google 前 10 实核（硬防呆锁），或任一门禁尚未补全/结论不明确。
- **`REJECT — Drop This Candidate`**——已完成 Gate 1 实核，且命中以下任一条件：Gate 2 触碰合规红线、Gate 1 `giant_locked = yes`、Gate 1 `ai_overview = severe`，或 Gate 3 标出 `SUSPECTED_EXPIRED_DOMAIN_REREG` 且前 10 无其他真实弱站/新站。
- **`GO — Build Lean MVP`**——三道门禁全部清晰通过。

### 首屏防流失 3 条准则（面向 `GO` 候选方向）

1. **首屏预载生活场景一键示例**——访客 3 秒内点选即可看到真实输出结果，避免面对空白表单发呆。
2. **一眼亮明省钱 / 省时锚点**——在首屏标题与副标题中用直白语言给出量化收益，避免堆砌技术黑话。
3. **折叠进阶参数**——首屏仅保留 1–3 个核心控件，将边缘选项与高级参数收入默认折叠区块。

---

## 单文件离线 HTML 评分卡

在任意现代浏览器中直接通过 `file://` 打开 [`demo/serp-gate-scorecard.html`](./demo/serp-gate-scorecard.html)：

- **严格离线安全策略**：内置 `Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none';`——零外部字体、零 CDN 资源、零统计脚本、零网络请求。
- **零成本一键直链**：输入候选英文关键词与可选竞品/候选域名（接受 `http://`、`https://` 或裸域名，自动清洗协议、路径、端口与前导 `www.`），即时生成美区无个性化 Google（`hl=en&gl=us&pws=0`）、Wayback Machine（`web.archive.org`）与 RDAP（`rdap.org`）的打开与复制链接。
- **硬防呆锁与变更自动重置**：未勾选美区 Google 前 10 实核前，顶部与底部结论牌均强制锁定黄灯 **`HOLD — Do Not Buy Domain`**。修改关键词时会自动重置 Gate 1 与 Gate 2 并重新激活锁定；修改域名时会自动清空 Gate 3 老米验尸输入与结论，防止旧裁决串用到新候选词上。
- **内置年份差自动判定**：填入 RDAP（`1985`–`2035`）与 Wayback（`1996`–`2035`）年份后自动计算差值，并自动选中 `SUSPECTED_EXPIRED_DOMAIN_REREG`（`>= 1`）或 `CLEAN_CONSISTENT`（`<= 0`）。
- **5 秒公开淘汰反例一键体验**：内置两个公开反例：
  - **反例 1（`ai code security scanner` / `snyk.io`）**——巨头焊死企业级 SERP（`RDAP 2015` vs `Wayback 2015`，弱站 `0` 个，`giantLocked = yes`）-> `REJECT — Drop This Candidate`。
  - **反例 2（`wcag compliance checker` / `wcagcompliancecheck.com`）**——过期老米重注（`RDAP 2026` vs `Wayback 2018`，差值 `+8y`，`SUSPECTED_EXPIRED_DOMAIN_REREG`）-> `REJECT — Drop This Candidate`。
- **首屏自查清单与 Markdown 导出**：实时统计 3 条首屏防流失自查进度（`0 / 3`），提供实时 Markdown 评估单预览、一键复制与本地下载（`serp-gate-<slug>.md`）。

---

## CLI 参数与状态码（`scripts/domain_autopsy.py`）

仅需 **Python 3.10+**（纯标准库）。支持位置参数、`-d/--domain` 与 `-i/--input`，会在规范化后自动去重并保留输入顺序。

### 参数说明

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `domains...` | — | 一个或多个裸域名或 `http://` / `https://` URL（位置参数） |
| `-d`, `--domain <host>` | `[]` | 待验尸的域名或 URL（可重复传入） |
| `-i`, `--input <file>` | — | UTF-8 文本文件路径，每行一个域名/URL（自动忽略空行、`#` 注释行及行内 ` #` 注释） |
| `--json` | 关闭 | 输出格式化 JSON 数组（与 `--markdown` 互斥） |
| `--markdown` | 关闭 | 输出 Markdown 表格（与 `--json` 互斥） |
| `--timeout <sec>` | `10.0` | 单次 HTTP 请求超时秒数（须 `> 0`） |
| `--workers <n>` | `4` | 最大并发查询线程数（须 `>= 1`） |
| `--rdap-base <url>` | `https://rdap.org/domain` | 自定义 RDAP 端点（仅允许 `http://` 或 `https://`，便于本地 Mock 测试） |
| `--wayback-base <url>` | `https://web.archive.org/cdx/search/cdx` | 自定义 Wayback CDX API 端点（仅允许 `http://` 或 `https://`） |
| `-h`, `--help` | — | 打印帮助信息并退出 |

**输入校验与退出码：**
- 仅接受裸域名或 `http://` / `https://` URL；非法协议（如 `file://`、`ftp://`、`javascript:`、`data:`、`mailto:` 及协议相对路径 `//...`）或非法域名语法会被安全记为 `INVALID_DOMAIN`，不会中断整批查询。
- 退出码 `0` 表示批量执行完成（单条域名的上游异常或非法输入均记录在各条结果的 `status` 与 `errors` 字段中）；退出码 `2` 表示命令行参数错误或 `--input` 文件不存在。

### 验尸状态码

| 状态码 | 判定规则 / 含义 | 建议动作 |
| --- | --- | --- |
| `SUSPECTED_EXPIRED_DOMAIN_REREG` | `rdap_registration_year - wayback_earliest_year >= 1` | 切勿将其当作真实新站；请人工打开 `https://web.archive.org/web/*/<domain>` 复核历史。 |
| `CLEAN_CONSISTENT` | Wayback 最早存档年份 `>=` RDAP 注册年份（`year_gap <= 0`） | 域名注册年份与历史存档一致，无重注异常。 |
| `NO_WAYBACK_ARCHIVE` | RDAP 注册有效，且 Wayback CDX 自 1996 年起无历史存档 | 未发现历史存档，符合新站特征。 |
| `INVALID_DOMAIN` | 域名格式非法或包含不允许的 URL 协议 | 修正为裸域名或 `http://` / `https://` URL。 |
| `RDAP_NOT_FOUND` | RDAP 返回 HTTP `404`（未注册域名或该后缀暂不支持 RDAP） | 通过 `rdap.org` / 注册商 WHOIS 与 Wayback 人工复核（`HOLD`）。 |
| `RDAP_ERROR` | RDAP 出现 HTTP/网络/超时/JSON 异常，或响应缺少 `registration` 注册年份 | 重试或人工核查后再决定（`HOLD`）。 |
| `WAYBACK_ERROR` | RDAP 查询成功，但 Wayback CDX 请求失败或时间戳无法解析 | 调大 `--timeout` 重试，或手动打开 Wayback 核验（`HOLD`）。 |

---

## 仓库目录结构

| 路径 | 类型 | 说明 |
| --- | --- | --- |
| [`demo/serp-gate-scorecard.html`](./demo/serp-gate-scorecard.html) | 离线 HTML 应用 | 单文件美区 SERP 与老米验尸评分卡（严格 CSP，零外部请求） |
| [`scripts/domain_autopsy.py`](./scripts/domain_autopsy.py) | Python 3 CLI | 零依赖并发 RDAP + Wayback Machine CDX 老米验尸脚本 |
| [`SKILL.md`](./SKILL.md) | Agent Skill | 通用 4 阶段 `$0` 选词排雷与美区 SERP 门禁 Skill（含 YAML Frontmatter） |
| [`README.md`](./README.md) | 文档 | 英文文档（默认主页） |
| [`README.zh-CN.md`](./README.zh-CN.md) | 文档 | 简体中文文档 |
| [`LICENSE`](./LICENSE) | 开源协议 | MIT License |
| [`.gitignore`](./.gitignore) | 配置 | 忽略 Python 缓存、虚拟环境、系统元数据与本地 `domains.txt` |

### 作为 Agent Skill 使用

将 [`SKILL.md`](./SKILL.md) 与 [`scripts/domain_autopsy.py`](./scripts/domain_autopsy.py) 复制到你的编程助手 Skills 目录（兼容 Claude Code、Codex、Cursor 与 Antigravity）：

```bash
mkdir -p .agents/skills/zero-cost-serp-gate/scripts
cp SKILL.md .agents/skills/zero-cost-serp-gate/SKILL.md
cp scripts/domain_autopsy.py .agents/skills/zero-cost-serp-gate/scripts/domain_autopsy.py
```

---

## 适用边界

- **美区 Google 实核刻意保留人工打开**：`$0` 自动抓取 SERP 极易失效，且难以还原真实版面（AI Overview、答案卡片与广告占比）。Gate 1 刻意要求亲自在无痕窗口打开无个性化美区链接（`hl=en&gl=us&pws=0`）核验。
- **公共 RDAP 与 Wayback 覆盖范围存在差异**：部分国家顶级域（ccTLD）未开放公共 RDAP 端点（返回 `RDAP_NOT_FOUND`）；Wayback Machine CDX 属于公共归档接口，受限流与 `robots.txt` 屏蔽影响（`NO_WAYBACK_ARCHIVE` 仅代表无存档记录，不绝对等同于零建站历史）。
- **评分卡界面语言**：[`demo/serp-gate-scorecard.html`](./demo/serp-gate-scorecard.html) 当前采用简体中文交互标签，并搭配英文裁决标识（`GO — Build Lean MVP`、`HOLD — Do Not Buy Domain`、`REJECT — Drop This Candidate`）。

---

## 开源协议

MIT License — 详见 [LICENSE](./LICENSE)。
