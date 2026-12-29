# Zero-Cost SERP Gate

**English** | [简体中文](./README.zh-CN.md)

**A `$0` pre-build US Google SERP validation gate, RDAP + Wayback Machine expired-domain autopsy CLI, 100% offline single-file HTML scorecard, and universal Agent Skill.**

---

## Why This Exists

Before registering a domain or writing MVP code for an English micro-tool or utility site, indie builders routinely fall into three costly traps:

1. **Trusting Bing or scraped keyword lists without checking real US Google Top-10 results** (`hl=en&gl=us&pws=0`), only to launch into a SERP locked by high-authority incumbents or cannibalized by AI Overviews and zero-click answer boxes.
2. **Mistaking an expired-domain reregistration for a "brand-new small site"** — a ranking competitor with a recent RDAP registration year may actually carry years of prior Wayback Machine history and legacy backlinks.
3. **Buying domains and shipping code before running a compliance and real-SERP gate.**

`zero-cost-serp-gate` packages a complete **$0 validation gate** with **zero paid API keys** and **zero third-party Python dependencies** into three MIT-licensed components:

- **100% Offline Single-File HTML Scorecard ([`demo/serp-gate-scorecard.html`](./demo/serp-gate-scorecard.html))** — opens over `file://` under a strict Content-Security-Policy (`default-src 'none'`, zero external requests, zero trackers), enforces a hard foolproof lock (`HOLD — Do Not Buy Domain` until US Google Top-10 verification is checked), resets stale gates on input edits, ships with 2 public rejected examples, and exports a clean Markdown audit report.
- **Zero-Dependency Domain Autopsy CLI ([`scripts/domain_autopsy.py`](./scripts/domain_autopsy.py))** — pure Python 3.10+ standard library CLI that concurrently queries RDAP (`rdap.org`) and the Wayback Machine CDX API (`web.archive.org`) to flag `SUSPECTED_EXPIRED_DOMAIN_REREG`.
- **Universal Agent Skill ([`SKILL.md`](./SKILL.md))** — ready-to-use 4-stage workflow with standard YAML frontmatter for Claude Code, Codex, Cursor, and Antigravity.

---

## Quick Start

```bash
git clone https://github.com/keokeo/zero-cost-serp-gate.git
cd zero-cost-serp-gate

# 1. Open the 100% offline HTML scorecard
open demo/serp-gate-scorecard.html

# 2. Run a quick single-domain RDAP + Wayback autopsy (terminal summary)
python3 scripts/domain_autopsy.py --domain example.com

# 3. Audit multiple domains concurrently as a Markdown table
python3 scripts/domain_autopsy.py --domain example.com --domain iana.org --markdown

# 4. Batch-audit domains from a text file and export JSON
printf "example.com\niana.org\n" > domains.txt && python3 scripts/domain_autopsy.py --input domains.txt --json
```

> On Linux use `xdg-open demo/serp-gate-scorecard.html`; on Windows use `start demo/serp-gate-scorecard.html`. The CLI requires only **Python 3.10+** — no `pip install` and no API keys.

### Sample CLI Output

Markdown table (`--markdown`):

```markdown
| Domain | Status | RDAP Reg | RDAP Exp | Wayback Earliest | Gap (Y) | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `example.com` | `CLEAN_CONSISTENT` | 1995 | 2027 | 2002-01-20 | -7 | RDAP registered 1995 aligns with earliest Wayback snapshot (2002). |
| `iana.org` | `CLEAN_CONSISTENT` | 1995 | 2027 | 1997-12-10 | -2 | RDAP registered 1995 aligns with earliest Wayback snapshot (1997). |
```

Default terminal summary:

```text
[CLEAN_CONSISTENT] example.com | rdap=1995 | wayback=2002-01-20 gap=-7y
  -> RDAP registered 1995 aligns with earliest Wayback snapshot (2002).
```

---

## Three-Gate Workflow & Expired-Domain Autopsy

The full methodology in [`SKILL.md`](./SKILL.md) runs in four sequential stages:

```text
[Stage 1] Bing Webmaster Tools Free Discovery (en-US, Newly discovered, focused micro-sites)
     |
     v
[Stage 2] Strip 3 Bing Top-10 Illusions (Bing != US Google / UGC noise / Expired-domain trap)
     |
     v
[Stage 3] Three Hard Final Gates
            - Gate 1: US Unpersonalized Google Top-10 (hl=en&gl=us&pws=0)
            - Gate 2: Legal & Payment Compliance Red-Line Screen
            - Gate 3: RDAP + Wayback Expired-Domain Autopsy (scripts/domain_autopsy.py)
     |
     v
[Stage 4] If GO -> Enforce 3 Above-the-Fold Retention Rules for Beginner Utility Sites
```

### The Three Hard Final Gates

| Gate | What It Checks | Pass Condition | Lock / Reject Rule |
| --- | --- | --- | --- |
| **Gate 1 — US Google Top-10 Reality Check** | Opens real unpersonalized US search (`https://www.google.com/search?hl=en&gl=us&pws=0&q=<keyword>`) in an incognito window; evaluates genuine weak/new sites (`0`, `1-2`, `3+`), AI Overview / zero-click cannibalization (`none`, `partial`, `severe`), and incumbent lock-in (`no`, `yes`) | Verified live, `1-2` or `3+` genuine weak/new sites, not giant-locked (`no`), and AI Overview is `none` or `partial` | **Hard Lock:** Unchecked verification locks verdict to `HOLD — Do Not Buy Domain`. `giant_locked = yes` or `ai_overview = severe` triggers `REJECT`. |
| **Gate 2 — Legal & Payment Compliance** | Screens out security bypasses, jailbreaks, exploits, gray-hat scraping, trademark/copyright infringement, and restricted high-chargeback payment categories | Zero red lines (`pass`) | Any red-line hit triggers an immediate `REJECT`. |
| **Gate 3 — RDAP + Wayback Domain Autopsy** | Compares `rdap.org` registration year against the earliest Wayback Machine CDX snapshot since 1996 (`year_gap = rdap_registration_year - wayback_earliest_year`) | `CLEAN_CONSISTENT` (`year_gap <= 0`) or `NO_WAYBACK_ARCHIVE` | `year_gap >= 1` flags `SUSPECTED_EXPIRED_DOMAIN_REREG`. Triggers `REJECT` if `0` other genuine weak/new sites exist in Top 10; otherwise `HOLD` until remaining competitors are verified. |

### Final Decision Matrix

- **`HOLD — Do Not Buy Domain`** — Gate 1 US Google Top-10 has **not** been opened and checked (hard lock), or any gate is incomplete or inconclusive.
- **`REJECT — Drop This Candidate`** — Gate 1 is verified and any of the following holds: Gate 2 compliance red line, Gate 1 `giant_locked = yes`, Gate 1 `ai_overview = severe`, or Gate 3 `SUSPECTED_EXPIRED_DOMAIN_REREG` with `0` other genuine weak/new sites in Top 10.
- **`GO — Build Lean MVP`** — All three gates pass cleanly.

### Above-the-Fold 3 Retention Rules (for `GO` Candidates)

1. **Preload a one-click real-life example above the fold** — visitors get a meaningful result within 3 seconds instead of staring at a blank form.
2. **State a concrete time-saved or money-saved anchor immediately** — spell out the tangible payoff in the hero headline/subhead in plain language.
3. **Collapse advanced parameters by default** — keep only 1–3 essential controls visible on first load and tuck power-user toggles into a collapsible disclosure block.

---

## Offline HTML Scorecard

Open [`demo/serp-gate-scorecard.html`](./demo/serp-gate-scorecard.html) directly in any modern browser over `file://`:

- **Strict Offline Security**: Enforces `Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none';` — zero external fonts, zero CDN assets, zero analytics, and zero network calls.
- **Zero-Cost Direct Links**: Enter a candidate English keyword and an optional competitor/candidate domain (accepts `http://`, `https://`, or bare domains; strips protocol, path, port, and leading `www.`) to generate one-click Open and Copy links for US unpersonalized Google (`hl=en&gl=us&pws=0`), Wayback Machine (`web.archive.org`), and RDAP (`rdap.org`).
- **Hard Lock & Stale-State Auto-Reset**: Both top and bottom verdict banners stay locked on yellow **`HOLD — Do Not Buy Domain`** until US Google Top-10 verification is checked. Editing the keyword automatically resets Gate 1 and Gate 2 and re-engages the lock; editing the domain automatically clears Gate 3 autopsy inputs and verdict so prior decisions never leak onto a new candidate.
- **Built-In Year-Gap Calculator**: Entering RDAP (`1985`–`2035`) and Wayback (`1996`–`2035`) years automatically computes the year gap and selects `SUSPECTED_EXPIRED_DOMAIN_REREG` (`>= 1`) or `CLEAN_CONSISTENT` (`<= 0`).
- **5-Second Public Rejected Demos**: Load two built-in public cases in one click:
  - **Example 1 (`ai code security scanner` / `snyk.io`)** — giant-locked enterprise SERP (`RDAP 2015` vs `Wayback 2015`, `0` weak sites, `giantLocked = yes`) -> `REJECT — Drop This Candidate`.
  - **Example 2 (`wcag compliance checker` / `wcagcompliancecheck.com`)** — expired-domain reregistration (`RDAP 2026` vs `Wayback 2018`, gap `+8y`, `SUSPECTED_EXPIRED_DOMAIN_REREG`) -> `REJECT — Drop This Candidate`.
- **Retention Checklist & Markdown Export**: Tracks the 3 above-the-fold retention rules (`0 / 3`), previews the live Markdown scorecard, and supports one-click clipboard copy or local download (`serp-gate-<slug>.md`).

---

## CLI Reference (`scripts/domain_autopsy.py`)

Requires **Python 3.10+** (standard library only). Accepts positional domains, `-d/--domain`, and `-i/--input`, deduplicating normalized targets while preserving order.

### Options

| Flag | Default | Description |
| --- | --- | --- |
| `domains...` | — | Positional bare domains or `http://` / `https://` URLs |
| `-d`, `--domain <host>` | `[]` | Domain or URL to inspect (repeatable) |
| `-i`, `--input <file>` | — | UTF-8 text file with one domain/URL per line (blank lines, `#` lines, and inline ` #` comments ignored) |
| `--json` | off | Output results as a formatted JSON array (mutually exclusive with `--markdown`) |
| `--markdown` | off | Output results as a Markdown table (mutually exclusive with `--json`) |
| `--timeout <sec>` | `10.0` | Per-request HTTP timeout in seconds (must be `> 0`) |
| `--workers <n>` | `4` | Maximum concurrent worker threads (must be `>= 1`) |
| `--rdap-base <url>` | `https://rdap.org/domain` | Custom RDAP base URL (`http://` or `https://` only; useful for local mock tests) |
| `--wayback-base <url>` | `https://web.archive.org/cdx/search/cdx` | Custom Wayback CDX API base URL (`http://` or `https://` only) |
| `-h`, `--help` | — | Print help message and exit |

**Input validation & exit codes:**
- Only bare domains or `http://` / `https://` URLs are accepted; disallowed schemes (`file://`, `ftp://`, `javascript:`, `data:`, `mailto:`, protocol-relative `//...`) and malformed hostnames are recorded as `INVALID_DOMAIN` without aborting the batch.
- Exit code `0` indicates the batch finished running (per-domain lookup errors and invalid inputs are captured cleanly in each item's `status` and `errors` fields). Exit code `2` indicates CLI argument or missing-file errors.

### Autopsy Status Codes

| Status | Trigger Rule / Meaning | Recommended Action |
| --- | --- | --- |
| `SUSPECTED_EXPIRED_DOMAIN_REREG` | `rdap_registration_year - wayback_earliest_year >= 1` | Do not treat this domain as a genuine new site; inspect `https://web.archive.org/web/*/<domain>` manually. |
| `CLEAN_CONSISTENT` | Earliest Wayback snapshot year `>=` RDAP registration year (`year_gap <= 0`) | Registration age aligns with archive history. |
| `NO_WAYBACK_ARCHIVE` | Valid RDAP registration with no Wayback CDX snapshots since 1996 | No prior archive snapshots found; consistent with a fresh domain. |
| `INVALID_DOMAIN` | Malformed domain syntax or disallowed URL scheme | Fix input to a bare domain or `http://` / `https://` URL. |
| `RDAP_NOT_FOUND` | RDAP returned HTTP `404` (unregistered domain or unsupported TLD) | Verify manually via `rdap.org` / registrar WHOIS and Wayback (`HOLD`). |
| `RDAP_ERROR` | RDAP HTTP/network/timeout/JSON error or missing `registration` event year | Retry or inspect manually before deciding (`HOLD`). |
| `WAYBACK_ERROR` | RDAP succeeded, but Wayback CDX request failed or returned an unparseable timestamp | Retry with higher `--timeout` or open Wayback manually (`HOLD`). |

---

## Repository Structure

| Path | Type | Description |
| --- | --- | --- |
| [`demo/serp-gate-scorecard.html`](./demo/serp-gate-scorecard.html) | Offline HTML App | Single-file US SERP & domain autopsy scorecard (strict CSP, zero external calls) |
| [`scripts/domain_autopsy.py`](./scripts/domain_autopsy.py) | Python 3 CLI | Zero-dependency concurrent RDAP + Wayback Machine CDX autopsy script |
| [`SKILL.md`](./SKILL.md) | Agent Skill | Universal 4-stage `$0` keyword screening & US SERP gate skill (YAML frontmatter) |
| [`README.md`](./README.md) | Documentation | English documentation (default homepage) |
| [`README.zh-CN.md`](./README.zh-CN.md) | Documentation | Simplified Chinese documentation |
| [`LICENSE`](./LICENSE) | Legal | MIT License |
| [`.gitignore`](./.gitignore) | Config | Ignores Python cache, virtual environments, OS metadata, and local `domains.txt` |

### Using as an Agent Skill

Copy [`SKILL.md`](./SKILL.md) and [`scripts/domain_autopsy.py`](./scripts/domain_autopsy.py) into your coding agent's skills directory (compatible with Claude Code, Codex, Cursor, and Antigravity):

```bash
mkdir -p .agents/skills/zero-cost-serp-gate/scripts
cp SKILL.md .agents/skills/zero-cost-serp-gate/SKILL.md
cp scripts/domain_autopsy.py .agents/skills/zero-cost-serp-gate/scripts/domain_autopsy.py
```

---

## Scope & Limitations

- **Live US Google inspection is intentionally manual:** `$0` SERP scraping breaks easily and misrepresents real search layouts (AI Overviews, widgets, ads). Gate 1 intentionally requires opening the unpersonalized US URL (`hl=en&gl=us&pws=0`) yourself.
- **Public RDAP and Wayback coverage varies:** Some ccTLDs do not expose public RDAP endpoints (`RDAP_NOT_FOUND`), and Wayback Machine CDX is a public archive subject to rate limits and `robots.txt` exclusions (`NO_WAYBACK_ARCHIVE` means no snapshot was archived, not an absolute guarantee of zero prior history).
- **Scorecard UI language:** [`demo/serp-gate-scorecard.html`](./demo/serp-gate-scorecard.html) uses Simplified Chinese interface labels paired with English verdict tags (`GO — Build Lean MVP`, `HOLD — Do Not Buy Domain`, `REJECT — Drop This Candidate`).

---

## License

MIT License — see [LICENSE](./LICENSE).
