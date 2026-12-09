from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .engine import required_coverage, validate_record
from .flourish import extract_flourish_data, load_source, normalize_capital_gain_rows


def create_research_plan(ticker: str, issuer_id: str, metric: str, scope: str,
                         adapter: dict[str, Any]) -> dict[str, Any]:
    """Create a provider-neutral plan for a browser agent or human collector."""
    ticker = ticker.strip().upper()
    probe = {
        "ticker": ticker, "issuer_id": issuer_id, "metric": metric, "scope": scope,
        "evidence_status": "REVIEW_REQUIRED", "observations": [],
        "sources": [{"url": f"https://{adapter.get('allowed_domains', ['invalid.local'])[0]}"}],
    }
    errors = [error for error in validate_record(probe, adapter)
              if not error.startswith("Observation")]
    if errors:
        raise ValueError("; ".join(errors))
    metric_config = adapter["metrics"][metric]
    return {
        "request": {"ticker": ticker, "issuer_id": issuer_id, "metric": metric, "scope": scope,
                    "source_policy": "ISSUER_ONLY"},
        "adapter": {"display_name": adapter.get("display_name"), "metric_status": metric_config["status"],
                    "native_metric": metric_config["native_metric"]},
        "collection": {
            "source_priority": adapter.get("source_priority", []),
            "allowed_domains": adapter.get("allowed_domains", []),
            "required_coverage_checks": required_coverage(probe, adapter),
            "scope_instruction": adapter.get("scope_requirements", {}).get(
                "YEAR" if scope.startswith("YEAR:") else scope),
            "prohibited_shortcuts": adapter.get("prohibited_shortcuts", []),
        },
        "completion_rule": "Return a complete evidence record; use REVIEW_REQUIRED or an access status when any required check is incomplete.",
        "observation_contract": {
            "required": ["raw_label", "raw_value", "period", "value_state"],
            "value_states": ["EXPLICIT_VALUE", "EXPLICIT_ZERO", "NOT_APPLICABLE", "NOT_REPORTED", "MISSING", "DASH_UNDEFINED"],
        },
    }


def collect_flourish_rows(source: str, ticker: str | None = None) -> dict[str, Any]:
    """Collect and normalize a public issuer-embedded Flourish table."""
    normalized = normalize_capital_gain_rows(extract_flourish_data(load_source(source)))
    rows = normalized["rows"]
    if ticker:
        target = ticker.strip().upper()
        rows = [row for row in rows if (row.get("ticker") or "").upper() == target]
    return {
        "collector": "FLOURISH_PUBLIC_EMBED",
        "source": source,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "title": normalized["title"],
        "ticker_filter": ticker.strip().upper() if ticker else None,
        "match_count": len(rows),
        "rows": rows,
        "evidence_status": "REVIEW_REQUIRED",
        "review_reason": "Map raw columns to an issuer metric and inspect footnotes before creating confirmed evidence.",
    }
