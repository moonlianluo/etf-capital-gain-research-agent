from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import re
from typing import Any, Callable

from .engine import audit_record, classify_record, required_coverage
from .flourish import extract_flourish_data, load_source, normalize_capital_gain_rows
from .ishares import collect_ishares_fund_page

CAPITAL_GAIN_METRICS = {"SHORT_TERM_CAPITAL_GAIN", "LONG_TERM_CAPITAL_GAIN"}
CENTER_URL = "https://www.ishares.com/us/capital-gains-distributions"
EMBED_PATTERN = re.compile(r"(?:https?:)?//flo\.uri\.sh/visualisation/(\d+)(?:/embed)?", re.IGNORECASE)
YEAR_PATTERN = re.compile(r"\b(20\d{2})\b")


def load_fund_registry(path: str | Path) -> dict[str, Any]:
    registry = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(registry, dict):
        raise ValueError("Fund registry must be an object")
    return registry


def resolve_ishares_ticker(ticker: str, registry: dict[str, Any]) -> dict[str, str]:
    normalized = ticker.strip().upper()
    fund = registry.get(normalized)
    if not isinstance(fund, dict) or not fund.get("fund_url"):
        raise ValueError(f"Unsupported iShares ticker: {normalized}")
    return {"ticker": normalized, "fund_name": str(fund.get("fund_name", normalized)),
            "fund_url": str(fund["fund_url"])}


def discover_flourish_embeds(html_text: str) -> list[str]:
    identifiers = sorted(set(EMBED_PATTERN.findall(html_text)))
    return [f"https://flo.uri.sh/visualisation/{identifier}/embed" for identifier in identifiers]


def _target_year(scope: str, extracted: list[dict[str, Any]]) -> int | None:
    if scope.startswith("YEAR:"):
        return int(scope.split(":", 1)[1])
    years = []
    for item in extracted:
        match = YEAR_PATTERN.search(item.get("title") or "")
        if match:
            years.append(int(match.group(1)))
    return max(years) if years else None


def _relevant_final_tables(scope: str, tables: list[dict[str, Any]]) -> list[dict[str, Any]]:
    year = _target_year(scope, tables)
    if year is None:
        return []
    return [item for item in tables
            if str(year) in (item.get("title") or "") and "final" in (item.get("title") or "").lower()]


def research_ishares_ticker(ticker: str, metric: str, scope: str,
                            adapter: dict[str, Any], registry: dict[str, Any],
                            fetch: Callable[[str], str] = load_source,
                            refresh_center: bool = False) -> dict[str, Any]:
    fund = resolve_ishares_ticker(ticker, registry)
    record = collect_ishares_fund_page(fund["fund_url"], fund["ticker"], metric, scope,
                                       adapter, fetch(fund["fund_url"]))
    record["fund_name"] = fund["fund_name"]
    center_report: dict[str, Any] | None = None

    if metric in CAPITAL_GAIN_METRICS:
        seeded_urls = [str(url) for url in adapter.get("capital_gains_center", {}).get("known_embeds", [])]
        center_error = None
        discovered_urls: list[str] = []
        if refresh_center or not seeded_urls:
            try:
                center_html = fetch(CENTER_URL)
                discovered_urls = discover_flourish_embeds(center_html)
            except OSError as error:
                center_error = str(error)
        embed_urls = sorted(set(discovered_urls + seeded_urls))
        tables = []
        failures = []

        def fetch_table(url: str) -> dict[str, Any]:
            return {"url": url, **extract_flourish_data(fetch(url))}

        with ThreadPoolExecutor(max_workers=min(4, max(1, len(embed_urls)))) as executor:
            futures = {executor.submit(fetch_table, url): url for url in embed_urls}
            for future in as_completed(futures):
                url = futures[future]
                try:
                    tables.append(future.result())
                except (OSError, ValueError) as error:
                    failures.append({"url": url, "error": str(error)})
        relevant = _relevant_final_tables(scope, tables)
        normalized_rows = []
        matched_rows = []
        for table in relevant:
            normalized = normalize_capital_gain_rows(table)
            rows = normalized["rows"]
            normalized_rows.extend(rows)
            matched_rows.extend(row for row in rows if (row.get("ticker") or "").upper() == fund["ticker"])
            record["sources"].append({"url": table["url"], "title": table.get("title"),
                                      "source_type": "ISSUER_EMBEDDED_VISUALIZATION"})
        center_complete = bool(relevant) and not failures
        record["coverage"]["issuer_tax_or_distribution_center_checked"] = center_complete
        record["sources"].append({"url": CENTER_URL, "title": "Capital gains distributions",
                                  "source_type": "OFFICIAL_TAX_CENTER"})
        center_report = {
            "center_fetch_error": center_error,
            "discovery_mode": "live+adapter_seed" if discovered_urls else "adapter_seed",
            "seed_verified_at": adapter.get("capital_gains_center", {}).get("seed_verified_at"),
            "discovered_embeds": embed_urls,
            "relevant_final_tables": [{"url": item["url"], "title": item.get("title")} for item in relevant],
            "failed_embeds": failures,
            "rows_checked": len(normalized_rows),
            "ticker_matches": matched_rows,
            "absence_is_zero": False,
        }

    checks = required_coverage(record, adapter)
    complete = bool(record["observations"]) and all(record["coverage"].get(check) is True for check in checks)
    record["full_required_scope_checked"] = complete
    record["evidence_status"] = "CONFIRMED" if complete else "REVIEW_REQUIRED"
    record["collector_metadata"] = {**record.get("collector_metadata", {}),
                                    "resolver": "SUPPORTED_TICKER_REGISTRY",
                                    "capital_gains_center": center_report}
    return {"record": record, "audit": audit_record(record, adapter),
            "result": classify_record(record, adapter)}
