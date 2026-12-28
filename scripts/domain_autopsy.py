#!/usr/bin/env python3
"""Zero-cost RDAP + Wayback Machine expired-domain autopsy CLI.

Uses only the Python 3 standard library (no pip dependencies, no API keys).
Compares a domain's RDAP registration year against its earliest Wayback Machine
CDX archive snapshot to flag suspected expired-domain reregistrations.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable

DEFAULT_RDAP_BASE = "https://rdap.org/domain"
DEFAULT_WAYBACK_BASE = "https://web.archive.org/cdx/search/cdx"
USER_AGENT = "zero-cost-serp-gate/1.0 (+domain-autopsy)"

DOMAIN_LABEL_RE = re.compile(
    r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    r"(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+$"
)
YEAR_PREFIX_RE = re.compile(r"^(\d{4})")


@dataclass
class AutopsyResult:
    domain: str
    status: str
    rdap_registration_date: str | None = None
    rdap_registration_year: int | None = None
    rdap_expiration_date: str | None = None
    rdap_expiration_year: int | None = None
    wayback_has_archive: bool | None = None
    wayback_earliest_timestamp: str | None = None
    wayback_earliest_date: str | None = None
    wayback_earliest_year: int | None = None
    year_gap: int | None = None
    rdap_url: str = ""
    wayback_url: str = ""
    errors: list[str] = field(default_factory=list)
    summary: str = ""


def validate_http_base(url: str, flag_name: str) -> str:
    """Ensure base URLs only use http:// or https:// with a valid host."""
    cleaned = url.strip()
    parsed = urllib.parse.urlsplit(cleaned)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(
            f"{flag_name} must be a valid http:// or https:// URL (got: {url!r})"
        )
    return cleaned.rstrip("/")


def parse_domain_input(raw: str) -> tuple[str, str | None]:
    """Validate scheme and extract a clean lowercase domain host.

    Allows only explicit http:// or https:// URLs, or bare domains
    (optionally with :port and /path). Rejects all other schemes such as
    file://, ftp://, javascript:, data:, or mailto:.
    """
    text = raw.strip().strip("\"'<>")
    if not text:
        return "", "Empty domain input."

    if "://" in text:
        parsed = urllib.parse.urlsplit(text)
        scheme = (parsed.scheme or "").lower()
        if scheme not in ("http", "https"):
            return (
                "",
                f"Disallowed URL scheme '{scheme}://': only http://, https://, or bare domains are allowed.",
            )
        host = parsed.hostname or ""
    elif text.startswith("//"):
        return (
            "",
            "Protocol-relative URLs ('//...') are not accepted; use http://, https://, or a bare domain.",
        )
    else:
        candidate = re.split(r"[/?#\s]", text, maxsplit=1)[0]
        if ":" in candidate:
            left, right = candidate.split(":", 1)
            if right.isdigit() and 1 <= int(right) <= 65535 and "." in left and "@" not in left:
                candidate = left
            else:
                return (
                    "",
                    f"Disallowed URL scheme or malformed host:port in {raw!r}; only http://, https://, or bare domains are allowed.",
                )
        if "@" in candidate:
            return "", f"Invalid domain syntax (unexpected '@'): {raw!r}"
        host = candidate

    host = host.strip().lower().rstrip(".")
    if host.startswith("www.") and host.count(".") >= 2:
        host = host[4:]

    if not is_valid_domain(host):
        return "", f"Invalid domain syntax: {raw!r}"
    return host, None


def normalize_domain(raw: str) -> str:
    """Return normalized lowercase domain host, or empty string if invalid."""
    domain, _err = parse_domain_input(raw)
    return domain


def is_valid_domain(domain: str) -> bool:
    if not domain or len(domain) > 253:
        return False
    return bool(DOMAIN_LABEL_RE.match(domain))


def extract_year(date_str: str | None) -> int | None:
    if not isinstance(date_str, str):
        return None
    match = YEAR_PREFIX_RE.match(date_str.strip())
    if not match:
        return None
    year = int(match.group(1))
    if 1980 <= year <= 2100:
        return year
    return None


def format_wayback_date(ts: str) -> str | None:
    if len(ts) >= 8 and ts[:8].isdigit():
        return f"{ts[0:4]}-{ts[4:6]}-{ts[6:8]}"
    if len(ts) >= 4 and ts[:4].isdigit():
        return ts[0:4]
    return None


def fetch_json(url: str, timeout: float) -> tuple[Any | None, int | None, str | None]:
    """Fetch JSON from an http/https endpoint with complete error handling."""
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme not in ("http", "https"):
        return None, None, f"Disallowed URL scheme: {parsed.scheme}"

    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status_code = getattr(resp, "status", 200)
            body = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        return None, exc.code, f"HTTP {exc.code}: {exc.reason}"
    except urllib.error.URLError as exc:
        reason = exc.reason
        if isinstance(reason, (TimeoutError, socket.timeout)):
            return None, None, f"Request timed out after {timeout}s"
        return None, None, f"Network error: {reason}"
    except (TimeoutError, socket.timeout):
        return None, None, f"Request timed out after {timeout}s"
    except OSError as exc:
        return None, None, f"OS error: {exc}"

    try:
        payload = json.loads(body)
    except json.JSONDecodeError as exc:
        return None, status_code, f"Invalid JSON response: {exc.msg}"

    return payload, status_code, None


def query_rdap(
    domain: str, rdap_base: str, timeout: float
) -> tuple[dict[str, Any], str | None, bool]:
    """Return (parsed_dates_dict, error_message, is_not_found)."""
    url = f"{rdap_base}/{urllib.parse.quote(domain, safe='')}"
    payload, status_code, err = fetch_json(url, timeout=timeout)
    if err is not None:
        return {"url": url}, f"RDAP: {err}", status_code == 404

    if not isinstance(payload, dict):
        return {"url": url}, "RDAP: Unexpected JSON root type (expected object)", False

    events = payload.get("events")
    reg_date: str | None = None
    exp_date: str | None = None

    if isinstance(events, list):
        for event in events:
            if not isinstance(event, dict):
                continue
            action = str(event.get("eventAction", "")).strip().lower()
            event_date = event.get("eventDate")
            if not isinstance(event_date, str):
                continue
            if action == "registration" and reg_date is None:
                reg_date = event_date.strip()
            elif action == "expiration" and exp_date is None:
                exp_date = event_date.strip()

    return (
        {
            "url": url,
            "registration_date": reg_date,
            "registration_year": extract_year(reg_date),
            "expiration_date": exp_date,
            "expiration_year": extract_year(exp_date),
        },
        None,
        False,
    )


def query_wayback(
    domain: str, wayback_base: str, timeout: float
) -> tuple[dict[str, Any], str | None]:
    """Query Wayback Machine CDX API for the earliest snapshot since 1996."""
    sep = "&" if "?" in wayback_base else "?"
    query = urllib.parse.urlencode(
        {
            "url": domain,
            "output": "json",
            "fl": "timestamp",
            "limit": "1",
            "from": "1996",
        }
    )
    url = f"{wayback_base}{sep}{query}"
    payload, _status_code, err = fetch_json(url, timeout=timeout)
    if err is not None:
        return {}, f"Wayback: {err}"

    if not isinstance(payload, list):
        return {}, "Wayback: Unexpected JSON root type (expected list)"

    # CDX returns [] or [["timestamp"]] when there are no snapshots.
    if len(payload) < 2:
        return {
            "has_archive": False,
            "earliest_timestamp": None,
            "earliest_date": None,
            "earliest_year": None,
        }, None

    row = payload[1]
    raw_ts: str | None = None
    if isinstance(row, list) and row:
        raw_ts = str(row[0]).strip()
    elif isinstance(row, str):
        raw_ts = row.strip()

    earliest_year = extract_year(raw_ts)
    if not raw_ts or earliest_year is None:
        return {}, f"Wayback: Could not parse timestamp ({raw_ts!r})"

    return (
        {
            "has_archive": True,
            "earliest_timestamp": raw_ts,
            "earliest_date": format_wayback_date(raw_ts),
            "earliest_year": earliest_year,
        },
        None,
    )


def inspect_domain(
    raw_domain: str,
    rdap_base: str,
    wayback_base: str,
    timeout: float,
) -> AutopsyResult:
    domain, parse_err = parse_domain_input(raw_domain)
    if parse_err or not is_valid_domain(domain):
        return AutopsyResult(
            domain=raw_domain.strip(),
            status="INVALID_DOMAIN",
            errors=[parse_err or f"Invalid domain syntax: {raw_domain!r}"],
            summary="Skipped invalid domain or disallowed URL scheme.",
        )

    rdap_info, rdap_err, rdap_not_found = query_rdap(domain, rdap_base, timeout)
    wayback_info, wayback_err = query_wayback(domain, wayback_base, timeout)

    errors: list[str] = []
    if rdap_err:
        errors.append(rdap_err)
    if wayback_err:
        errors.append(wayback_err)

    reg_date = rdap_info.get("registration_date")
    reg_year = rdap_info.get("registration_year")
    exp_date = rdap_info.get("expiration_date")
    exp_year = rdap_info.get("expiration_year")

    wb_has = wayback_info.get("has_archive")
    wb_ts = wayback_info.get("earliest_timestamp")
    wb_date = wayback_info.get("earliest_date")
    wb_year = wayback_info.get("earliest_year")

    year_gap: int | None = None
    if reg_year is not None and wb_year is not None:
        year_gap = reg_year - wb_year

    if rdap_not_found:
        status = "RDAP_NOT_FOUND"
        summary = "RDAP returned 404 (domain unregistered or unsupported TLD)."
    elif rdap_err:
        status = "RDAP_ERROR"
        summary = "RDAP lookup failed; verify manually via rdap.org."
    elif reg_year is None:
        status = "RDAP_ERROR"
        errors.append("RDAP: Response did not include a registration event year")
        summary = "RDAP succeeded but lacked a registration date."
    elif wayback_err:
        status = "WAYBACK_ERROR"
        summary = f"RDAP registered {reg_year}, but Wayback CDX lookup failed."
    elif not wb_has or wb_year is None:
        status = "NO_WAYBACK_ARCHIVE"
        summary = f"RDAP registered {reg_year}; no Wayback archive snapshots found."
    elif year_gap is not None and year_gap >= 1:
        status = "SUSPECTED_EXPIRED_DOMAIN_REREG"
        summary = (
            f"RDAP registered {reg_year}, but Wayback archive dates back to {wb_year} "
            f"(gap +{year_gap}y): likely expired domain reregistration."
        )
    else:
        status = "CLEAN_CONSISTENT"
        summary = (
            f"RDAP registered {reg_year} aligns with earliest Wayback snapshot ({wb_year})."
        )

    return AutopsyResult(
        domain=domain,
        status=status,
        rdap_registration_date=reg_date,
        rdap_registration_year=reg_year,
        rdap_expiration_date=exp_date,
        rdap_expiration_year=exp_year,
        wayback_has_archive=wb_has,
        wayback_earliest_timestamp=wb_ts,
        wayback_earliest_date=wb_date,
        wayback_earliest_year=wb_year,
        year_gap=year_gap,
        rdap_url=str(rdap_info.get("url", "")),
        wayback_url=f"https://web.archive.org/web/*/{domain}",
        errors=errors,
        summary=summary,
    )


def load_domains(
    positional: Iterable[str],
    flagged: Iterable[str],
    input_path: str | None,
) -> list[str]:
    raw_items: list[str] = []
    raw_items.extend(flagged)
    raw_items.extend(positional)

    if input_path:
        path = Path(input_path)
        if not path.is_file():
            raise FileNotFoundError(f"Input file not found: {input_path}")
        for line in path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            # Support inline comments separated by whitespace + #
            if " #" in stripped:
                stripped = stripped.split(" #", 1)[0].strip()
            if stripped:
                raw_items.append(stripped)

    # Deduplicate after normalization while preserving order.
    seen: set[str] = set()
    ordered: list[str] = []
    for item in raw_items:
        key = normalize_domain(item) or item.strip()
        if not key or key in seen:
            continue
        seen.add(key)
        ordered.append(item)
    return ordered


def render_markdown(results: list[AutopsyResult]) -> str:
    lines = [
        "| Domain | Status | RDAP Reg | RDAP Exp | Wayback Earliest | Gap (Y) | Notes |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in results:
        rdap_reg = str(r.rdap_registration_year) if r.rdap_registration_year else "-"
        rdap_exp = str(r.rdap_expiration_year) if r.rdap_expiration_year else "-"
        wb_earliest = (
            r.wayback_earliest_date
            if r.wayback_earliest_date
            else ("None" if r.wayback_has_archive is False else "-")
        )
        gap = f"+{r.year_gap}" if isinstance(r.year_gap, int) and r.year_gap > 0 else (
            str(r.year_gap) if isinstance(r.year_gap, int) else "-"
        )
        note = r.summary.replace("|", "\\|")
        lines.append(
            f"| `{r.domain}` | `{r.status}` | {rdap_reg} | {rdap_exp} | {wb_earliest} | {gap} | {note} |"
        )
    return "\n".join(lines)


def render_text(results: list[AutopsyResult]) -> str:
    lines: list[str] = []
    for r in results:
        rdap_part = str(r.rdap_registration_year) if r.rdap_registration_year else "n/a"
        wb_part = (
            r.wayback_earliest_date
            if r.wayback_earliest_date
            else ("none" if r.wayback_has_archive is False else "n/a")
        )
        gap_part = f" gap={r.year_gap:+d}y" if isinstance(r.year_gap, int) else ""
        lines.append(f"[{r.status}] {r.domain} | rdap={rdap_part} | wayback={wb_part}{gap_part}")
        lines.append(f"  -> {r.summary}")
        if r.errors:
            lines.append(f"  -> errors: {'; '.join(r.errors)}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="domain_autopsy.py",
        description=(
            "Zero-cost RDAP + Wayback Machine domain age autopsy tool. "
            "Flags suspected expired-domain reregistrations (RDAP year - Wayback year >= 1)."
        ),
    )
    parser.add_argument(
        "domains",
        nargs="*",
        help="One or more domains or URLs to inspect.",
    )
    parser.add_argument(
        "-d",
        "--domain",
        action="append",
        default=[],
        help="Domain or URL to inspect (can be repeated).",
    )
    parser.add_argument(
        "-i",
        "--input",
        metavar="FILE",
        help="Path to a text file with one domain/URL per line (# comments ignored).",
    )
    fmt_group = parser.add_mutually_exclusive_group()
    fmt_group.add_argument(
        "--json",
        action="store_true",
        help="Output results as a formatted JSON array.",
    )
    fmt_group.add_argument(
        "--markdown",
        action="store_true",
        help="Output results as a Markdown table.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=10.0,
        help="Per-request HTTP timeout in seconds (default: 10.0).",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="Maximum concurrent worker threads (default: 4).",
    )
    parser.add_argument(
        "--rdap-base",
        default=DEFAULT_RDAP_BASE,
        help=f"RDAP base URL (default: {DEFAULT_RDAP_BASE}).",
    )
    parser.add_argument(
        "--wayback-base",
        default=DEFAULT_WAYBACK_BASE,
        help=f"Wayback CDX API base URL (default: {DEFAULT_WAYBACK_BASE}).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.timeout <= 0:
        parser.error("--timeout must be greater than 0")
    if args.workers < 1:
        parser.error("--workers must be at least 1")

    try:
        rdap_base = validate_http_base(args.rdap_base, "--rdap-base")
        wayback_base = validate_http_base(args.wayback_base, "--wayback-base")
    except ValueError as exc:
        parser.error(str(exc))

    try:
        targets = load_domains(args.domains, args.domain, args.input)
    except FileNotFoundError as exc:
        parser.error(str(exc))

    if not targets:
        parser.error("Provide at least one domain via positional args, --domain, or --input.")

    max_workers = min(args.workers, len(targets))
    results: list[AutopsyResult | None] = [None] * len(targets)

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        future_to_idx = {
            pool.submit(inspect_domain, item, rdap_base, wayback_base, args.timeout): idx
            for idx, item in enumerate(targets)
        }
        for future in concurrent.futures.as_completed(future_to_idx):
            idx = future_to_idx[future]
            try:
                results[idx] = future.result()
            except Exception as exc:  # Defensive catch-all so CLI never crashes mid-batch.
                domain = normalize_domain(targets[idx]) or targets[idx]
                results[idx] = AutopsyResult(
                    domain=domain,
                    status="RDAP_ERROR",
                    errors=[f"Unexpected error: {exc}"],
                    summary="Unhandled error during inspection.",
                )

    final_results = [r for r in results if r is not None]

    if args.json:
        print(json.dumps([asdict(r) for r in final_results], indent=2, ensure_ascii=False))
    elif args.markdown:
        print(render_markdown(final_results))
    else:
        print(render_text(final_results))

    return 0


if __name__ == "__main__":
    sys.exit(main())
