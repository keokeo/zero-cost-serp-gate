---
name: zero-cost-serp-gate
description: Zero-cost ($0) keyword screening, US Google SERP competition reality check, compliance screening, and RDAP + Wayback expired-domain autopsy workflow before buying a domain or building an MVP. Compatible with Claude Code, Codex, Cursor, and Antigravity.
---

# Zero-Cost SERP Gate (`$0` 出海选词排雷与美区 SERP 终审工作流)

Use this skill whenever evaluating a new English utility/micro-tool keyword, auditing a competitor domain, or deciding **GO / HOLD / REJECT** before registering a domain or writing MVP code.

**Core principle:** `$0` external API keys, zero paid SEO SaaS required, and **never issue `GO` without a real US unpersonalized Google Top-10 check**.

---

## Workflow Overview

```text
[1] Bing Webmaster Tools Free Discovery (en-US, Newly discovered, single-page micro-sites)
        |
        v
[2] Strip 3 Bing Top-10 Illusions (Bing != US Google / UGC noise / Expired-domain trap)
        |
        v
[3] Pass 3 Hard Final Gates
      - Gate 1: US Unpersonalized Google Top-10 (hl=en&gl=us&pws=0)
      - Gate 2: Legal & Payment Compliance Red-Line Check
      - Gate 3: RDAP + Wayback Domain Autopsy (scripts/domain_autopsy.py)
        |
        v
[4] If GO -> Enforce 3 Above-the-Fold Retention Rules for Beginner Utility Sites
```

---

## Stage 1: Bing Webmaster Tools Free Discovery (免费海选)

1. Open **Bing Webmaster Tools** (free, no paid subscription needed) and switch target market/locale to **United States (`en-US`)**.
2. Filter or inspect **`Newly discovered`** signals / emerging queries and referring pages.
3. **Target profile**: deliberately look for **unfamiliar single-page or focused utility micro-sites** (standalone calculators, converters, checkers, generators, formatters) rather than huge multi-category portals or SaaS documentation hubs.
4. Capture 5–20 candidate `(keyword, sample_domain)` pairs into a shortlist before running Stage 2 and Stage 3.

---

## Stage 2: Avoid the 3 Bing Top-10 Illusions (避开 Bing Top 10 三大假象)

Never treat a soft Bing SERP as proof of easy Google rankings. Actively filter out these three false positives:

1. **Illusion 1 — Bing Top-10 ≠ US Google Real Difficulty**
   - Bing frequently ranks newer or smaller sites in positions 1–10 for queries where US Google is already locked down by high-authority incumbents, government/edu domains, or enterprise SaaS platforms.
2. **Illusion 2 — Aggregator, Directory & Community Noise**
   - Forums, Q&A threads, repository mirrors, and generic tool directories in Bing or automated snippet scrapes can disguise whether real standalone tool sites can rank on Google Page 1.
3. **Illusion 3 — Expired-Domain Reregistration Masquerading as a "New Site"**
   - A competitor domain that looks "brand new" (recent RDAP registration date) may actually be an **expired domain reregistered** with years of prior Wayback Machine history and legacy link equity. Always verify with Gate 3.

---

## Stage 3: Three Hard Final Gates (三道终审门禁)

Evaluate every shortlisted candidate against all three gates. You can also record the evaluation interactively offline in [`demo/serp-gate-scorecard.html`](demo/serp-gate-scorecard.html).

### Gate 1 — US Unpersonalized Google Top-10 Reality Check

Open the exact unpersonalized US search URL in a clean/incognito browser window:

```text
https://www.google.com/search?hl=en&gl=us&pws=0&q=<URL_ENCODED_KEYWORD>
```

Check and record all three observations:

1. **New / Weak / Free-Subdomain Sites in Top 10**: count how many genuine small/new sites or free subdomains rank in the organic Top 10 (`0`, `1-2`, or `3+`).
2. **AI Overview / Zero-Click Answer Box**: judge whether Google's AI Overview or direct widget completely answers the query without needing a click (`none`, `partial`, or `severe`).
3. **Incumbent / Authority Lock-In**: judge whether the Top 10 is solidly locked by major brands, official docs, or entrenched high-authority domains (`no` or `yes`).

> **Hard Foolproof Rule:** If you have **not** actually opened and inspected the real US unpersonalized Google Top-10 results (`hl=en&gl=us&pws=0`), you MUST lock the verdict to **`HOLD — Do Not Buy Domain`**. Never guess Google difficulty from memory or Bing alone.

### Gate 2 — Legal & Payment Compliance Red-Line Screen

Verify the niche does **not** touch any red lines:

- Bypassing security controls, jailbreaks, scraping protected data, exploits, or gray-hat automation
- Trademark infringement, brand impersonation, or copyrighted asset piracy
- High-chargeback / restricted payment processor categories

Any red-line hit triggers an immediate **`REJECT`**.

### Gate 3 — RDAP + Wayback Machine Domain Autopsy

Run the zero-dependency Python 3 script against the candidate's "new/weak" competitor domain(s):

```bash
python3 scripts/domain_autopsy.py --domain <competitor-domain.com> --markdown
```

Or check a batch file:

```bash
python3 scripts/domain_autopsy.py --input domains.txt --json
```

Interpret the automated status:

| Status | Meaning | Action |
| --- | --- | --- |
| `CLEAN_CONSISTENT` | Earliest Wayback snapshot year `>=` RDAP registration year | Age is consistent; safe to treat as genuine registration age. |
| `NO_WAYBACK_ARCHIVE` | Valid RDAP registration, no Wayback archive since 1996 | No prior archive history; consistent with a fresh domain. |
| `SUSPECTED_EXPIRED_DOMAIN_REREG` | `rdap_registration_year - wayback_earliest_year >= 1` | **Expired-domain reregistration alert.** Do not count this site as a genuine new/weak competitor; inspect `https://web.archive.org/web/*/<domain>` manually. |
| `RDAP_NOT_FOUND` / `RDAP_ERROR` / `WAYBACK_ERROR` | Upstream lookup failed or TLD lacks RDAP | Manually check `https://rdap.org/domain/<domain>` and Wayback before deciding (`HOLD`). |

### Final Decision Matrix

- **`HOLD — Do Not Buy Domain`** (Mandatory Lock): Gate 1 US Google Top-10 was **not** actually opened and verified, OR any gate is incomplete / inconclusive.
- **`REJECT`**: Gate 1 verified AND any of the following is true:
  - Gate 2 hits a legal/payment compliance red line;
  - Gate 1 is locked by giants/authority sites (`giant_locked = yes`);
  - Gate 1 suffers severe AI Overview / zero-click cannibalization (`ai_overview = severe`);
  - Gate 3 flags `SUSPECTED_EXPIRED_DOMAIN_REREG` and there are `0` other genuine weak/new sites in Top 10.
- **`GO — Build Lean MVP`**: All three gates pass cleanly:
  - Gate 1 verified (`hl=en&gl=us&pws=0`), genuine weak/new sites `>= 1`, not giant-locked, not severely zero-clicked;
  - Gate 2 compliance passes with zero red lines;
  - Gate 3 autopsy confirms no expired-domain illusion (`CLEAN_CONSISTENT` or `NO_WAYBACK_ARCHIVE`).

---

## Stage 4: Beginner Utility-Site Above-the-Fold 3 Retention Rules (首屏防流失 3 准则)

Once a candidate passes with **`GO — Build Lean MVP`**, enforce these three rules in the first screen of your MVP:

1. **Preload a One-Click Real-Life Example Above the Fold (`首屏预载生活场景一键示例`)**
   - Visitors should be able to click once (or see a prefilled realistic scenario) and get a meaningful result within 3 seconds instead of facing an empty form.
2. **Show a Concrete Time-Saved or Money-Saved Anchor Immediately (`一眼亮明省钱 / 省时锚点`)**
   - State the tangible payoff in the hero headline/subhead (e.g., exact time saved, fee avoided, or manual steps eliminated) in plain language rather than technical jargon.
3. **Collapse Advanced Parameters by Default (`折叠进阶参数`)**
   - Keep only 1–3 essential controls visible on first load. Tuck edge-case toggles, formatting preferences, and power-user parameters inside a collapsible disclosure block.

---

## Standard Output Format for Agents

When reporting a SERP gate review, output a concise Markdown summary containing:

1. **Candidate Keyword & Sample Domain**
2. **Direct Verification Links** (US Google `hl=en&gl=us&pws=0`, Wayback Machine, RDAP)
3. **Gate 1 / Gate 2 / Gate 3 Findings** (including exact `domain_autopsy.py` output status & year gap)
4. **Final Verdict** (`GO — Build Lean MVP` / `HOLD — Do Not Buy Domain` / `REJECT`) with explicit rationale
5. **Above-the-Fold 3-Rule Plan** (if verdict is `GO`)
