from __future__ import annotations

from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

EVIDENCE_STATUSES = {"CONFIRMED", "REVIEW_REQUIRED", "NOT_FOUND", "ACCESS_BLOCKED"}
ADAPTER_STATUSES = {"draft", "calibrating", "verified", "deprecated"}
SCOPES = {"CURRENT_OR_LATEST", "FULL_AVAILABLE_HISTORY"}
REQUIRED_COVERAGE = {
    "fund_page_checked",
    "issuer_tax_or_distribution_center_checked",
    "pagination_or_load_more_checked",
    "downloads_checked",
    "footnotes_checked",
}


def load_adapter(path: str | Path) -> dict[str, Any]:
    adapter = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(adapter, dict):
        raise ValueError("Adapter must be a JSON object")
    return adapter


def _valid_scope(scope: Any) -> bool:
    if scope in SCOPES:
        return True
    if not isinstance(scope, str) or not scope.startswith("YEAR:"):
        return False
    try:
        year = int(scope.removeprefix("YEAR:"))
    except ValueError:
        return False
    return 1900 <= year <= datetime.now().year + 1


def _host_allowed(url: str, domains: list[str]) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return any(host == domain.lower() or host.endswith("." + domain.lower()) for domain in domains)


def _metric_config(record: dict[str, Any], adapter: dict[str, Any]) -> dict[str, Any] | None:
    metrics = adapter.get("metrics", {})
    return metrics.get(record.get("metric")) if isinstance(metrics, dict) else None


def validate_record(record: dict[str, Any], adapter: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required = ["ticker", "issuer_id", "metric", "scope", "evidence_status", "observations", "sources"]
    for field in required:
        if field not in record:
            errors.append(f"Missing required field: {field}")

    if not _valid_scope(record.get("scope")):
        errors.append("Invalid scope")
    if record.get("evidence_status") not in EVIDENCE_STATUSES:
        errors.append("Invalid evidence_status")
    if adapter.get("status") not in ADAPTER_STATUSES:
        errors.append("Invalid adapter status")
    if record.get("issuer_id") != adapter.get("issuer_id"):
        errors.append("Record issuer_id does not match adapter")
    if record.get("metric") and _metric_config(record, adapter) is None:
        errors.append("Metric is not supported by this issuer adapter")

    sources = record.get("sources")
    if not isinstance(sources, list) or not sources:
        errors.append("At least one source is required")
    else:
        allowed = adapter.get("allowed_domains", [])
        for index, source in enumerate(sources):
            if not isinstance(source, dict) or not source.get("url"):
                errors.append(f"Source {index} is missing a URL")
            elif not _host_allowed(source["url"], allowed):
                errors.append(f"Source {index} is outside adapter allowed_domains")

    observations = record.get("observations")
    if not isinstance(observations, list):
        errors.append("observations must be a list")
    else:
        for index, observation in enumerate(observations):
            for field in ("raw_label", "raw_value", "period"):
                if field not in observation:
                    errors.append(f"Observation {index} is missing {field}")

    if record.get("evidence_status") == "CONFIRMED" and not observations:
        errors.append("CONFIRMED evidence requires at least one observation")
    return errors


def _numeric_values(observations: list[dict[str, Any]], fields: list[str]) -> list[float]:
    values: list[float] = []
    for observation in observations:
        for field in fields:
            value = observation.get(field)
            if isinstance(value, (int, float)):
                values.append(float(value))
    return values


def classify_record(record: dict[str, Any], adapter: dict[str, Any]) -> dict[str, Any]:
    result = deepcopy(record)
    errors = validate_record(record, adapter)
    metric = _metric_config(record, adapter) or {}
    result["adapter_status"] = adapter.get("status", "draft")
    result["native_metric"] = metric.get("native_metric", "UNCONFIRMED")
    result["classification"] = "UNKNOWN"
    result["confidence"] = "LOW"
    result["review_reasons"] = list(errors)

    if errors:
        result["classification_reason"] = "Record failed validation."
        return result
    if adapter.get("status") != "verified":
        result["review_reasons"].append("Issuer adapter is not verified")
        result["classification_reason"] = "Evidence is retained for review; adapter is not verified."
        return result
    if record.get("evidence_status") != "CONFIRMED":
        result["review_reasons"].append("Evidence is not confirmed")
        result["classification_reason"] = "Only confirmed evidence can be classified."
        return result
    if not record.get("full_required_scope_checked"):
        result["review_reasons"].append("Required scope was not completely checked")
        result["classification_reason"] = "The requested scope is incomplete."
        return result

    rule = metric.get("classification_rule", {})
    fields = rule.get("numeric_fields", [])
    values = _numeric_values(record["observations"], fields)
    if not values:
        result["review_reasons"].append("No numeric values found for metric fields")
        result["classification_reason"] = "Required issuer-native values are missing."
        return result

    if any(value > 0 for value in values):
        result["classification"] = "YES"
        result["confidence"] = "HIGH"
        result["classification_reason"] = "At least one verified issuer-native value is positive."
    elif rule.get("explicit_zero_means_no") and all(value == 0 for value in values):
        result["classification"] = "NO"
        result["confidence"] = "HIGH"
        result["classification_reason"] = "All required issuer-native values are explicit zeros."
    else:
        result["review_reasons"].append("Negative condition is not defined by the metric rule")
        result["classification_reason"] = "The verified rule does not support a negative conclusion."
    return result


def audit_record(record: dict[str, Any], adapter: dict[str, Any]) -> dict[str, Any]:
    validation_errors = validate_record(record, adapter)
    coverage = record.get("coverage", {})
    if not isinstance(coverage, dict):
        coverage = {}
        validation_errors.append("coverage must be an object")

    missing_checks = sorted(check for check in REQUIRED_COVERAGE if coverage.get(check) is not True)
    blockers = list(validation_errors)
    if adapter.get("status") != "verified":
        blockers.append("Issuer adapter is not verified")
    if record.get("evidence_status") != "CONFIRMED":
        blockers.append("Evidence status is not CONFIRMED")
    if not record.get("full_required_scope_checked"):
        blockers.append("Requested scope is incomplete")
    blockers.extend(f"Coverage check incomplete: {check}" for check in missing_checks)

    return {
        "ticker": record.get("ticker"),
        "issuer_id": record.get("issuer_id"),
        "metric": record.get("metric"),
        "scope": record.get("scope"),
        "adapter_status": adapter.get("status"),
        "ready_for_classification": not blockers,
        "completed_coverage_checks": sorted(check for check in REQUIRED_COVERAGE if coverage.get(check) is True),
        "missing_coverage_checks": missing_checks,
        "blockers": blockers,
    }

