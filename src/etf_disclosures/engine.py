from __future__ import annotations

from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

EVIDENCE_STATUSES = {"CONFIRMED", "REVIEW_REQUIRED", "NOT_FOUND", "ACCESS_BLOCKED"}
ADAPTER_STATUSES = {"draft", "calibrating", "verified", "deprecated"}
VALUE_STATES = {"EXPLICIT_VALUE", "EXPLICIT_ZERO", "NOT_APPLICABLE", "NOT_REPORTED", "MISSING", "DASH_UNDEFINED"}
SCOPES = {"CURRENT_OR_LATEST", "FULL_AVAILABLE_HISTORY"}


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


def _scope_key(scope: Any) -> str | None:
    if isinstance(scope, str) and scope.startswith("YEAR:"):
        return "YEAR"
    return scope if scope in SCOPES else None


def _host_allowed(url: str, domains: list[str]) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return any(host == domain.lower() or host.endswith("." + domain.lower()) for domain in domains)


def _metric_config(record: dict[str, Any], adapter: dict[str, Any]) -> dict[str, Any] | None:
    metrics = adapter.get("metrics", {})
    return metrics.get(record.get("metric")) if isinstance(metrics, dict) else None


def required_coverage(record: dict[str, Any], adapter: dict[str, Any]) -> list[str]:
    metric = _metric_config(record, adapter) or {}
    coverage = metric.get("coverage_by_scope", {})
    checks = coverage.get(_scope_key(record.get("scope")), []) if isinstance(coverage, dict) else []
    return sorted(checks) if isinstance(checks, list) else []


def validate_record(record: dict[str, Any], adapter: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for field in ("ticker", "issuer_id", "metric", "scope", "evidence_status", "observations", "sources"):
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
    metric = _metric_config(record, adapter)
    if record.get("metric") and metric is None:
        errors.append("Metric is not supported by this issuer adapter")
    elif metric and metric.get("status") not in ADAPTER_STATUSES:
        errors.append("Invalid metric status")
    elif metric and not required_coverage(record, adapter):
        errors.append("Metric has no coverage requirements for this scope")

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
        numeric_fields = metric.get("classification_rule", {}).get("numeric_fields", []) if metric else []
        for index, observation in enumerate(observations):
            for field in ("raw_label", "raw_value", "period", "value_state"):
                if field not in observation:
                    errors.append(f"Observation {index} is missing {field}")
            if observation.get("value_state") not in VALUE_STATES:
                errors.append(f"Observation {index} has invalid value_state")
            numeric_values = [observation.get(field) for field in numeric_fields
                              if isinstance(observation.get(field), (int, float))]
            if observation.get("value_state") == "EXPLICIT_ZERO" and any(value != 0 for value in numeric_values):
                errors.append(f"Observation {index} marks a nonzero metric value as EXPLICIT_ZERO")
            if observation.get("value_state") == "EXPLICIT_VALUE" and numeric_values and all(value == 0 for value in numeric_values):
                errors.append(f"Observation {index} marks only zero metric values as EXPLICIT_VALUE")
    if record.get("evidence_status") == "CONFIRMED" and not observations:
        errors.append("CONFIRMED evidence requires at least one observation")
    return errors


def _finding(observations: list[dict[str, Any]], fields: list[str]) -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    for observation in observations:
        state = observation.get("value_state")
        for field in fields:
            value = observation.get(field)
            if state in {"EXPLICIT_VALUE", "EXPLICIT_ZERO"} and isinstance(value, (int, float)):
                items.append({"field": field, "value": float(value), "value_state": state,
                              "unit": observation.get("unit"), "period": observation.get("period")})
    status = "UNKNOWN"
    if any(item["value"] > 0 and item["value_state"] == "EXPLICIT_VALUE" for item in items):
        status = "POSITIVE"
    elif any(item["value"] < 0 and item["value_state"] == "EXPLICIT_VALUE" for item in items):
        status = "NEGATIVE"
    elif items and all(item["value"] == 0 and item["value_state"] == "EXPLICIT_ZERO" for item in items):
        status = "ZERO"
    return {"status": status, "values": items}


def classify_record(record: dict[str, Any], adapter: dict[str, Any]) -> dict[str, Any]:
    result = deepcopy(record)
    errors = validate_record(record, adapter)
    metric = _metric_config(record, adapter) or {}
    metric_status = metric.get("status", "draft")
    rule = metric.get("classification_rule", {})
    finding = _finding(record.get("observations", []), rule.get("numeric_fields", []))
    result.update(adapter_status=adapter.get("status", "draft"), metric_status=metric_status,
                  native_metric=metric.get("native_metric", "UNCONFIRMED"), finding=finding,
                  classification="UNKNOWN", confidence="LOW", review_reasons=list(errors))
    if errors:
        result["classification_reason"] = "Record failed validation."
        return result
    if metric_status != "verified":
        result["review_reasons"].append("Metric adapter is not verified")
        result["classification_reason"] = "Evidence is retained for review; this metric adapter is not verified."
        return result
    if record.get("evidence_status") != "CONFIRMED":
        result["review_reasons"].append("Evidence is not confirmed")
        result["classification_reason"] = "Only confirmed evidence can be classified."
        return result
    audit = audit_record(record, adapter)
    if not audit["ready_for_classification"]:
        result["review_reasons"].extend(reason for reason in audit["blockers"] if reason not in result["review_reasons"])
        result["classification_reason"] = "The requested evidence coverage is incomplete."
        return result
    if finding["status"] == "POSITIVE":
        result.update(classification="YES", confidence="HIGH", classification_reason="At least one verified issuer-native value is positive.")
    elif finding["status"] == "ZERO" and rule.get("explicit_zero_means_no"):
        result.update(classification="NO", confidence="HIGH", classification_reason="All required issuer-native values are explicit zeros.")
    else:
        result["review_reasons"].append("No conclusive explicit value state for this metric")
        result["classification_reason"] = "Missing, undefined, unreported, or inapplicable values do not support a negative conclusion."
    return result


def audit_record(record: dict[str, Any], adapter: dict[str, Any]) -> dict[str, Any]:
    validation_errors = validate_record(record, adapter)
    coverage = record.get("coverage", {})
    if not isinstance(coverage, dict):
        coverage = {}
        validation_errors.append("coverage must be an object")
    checks = required_coverage(record, adapter)
    missing_checks = [check for check in checks if coverage.get(check) is not True]
    metric = _metric_config(record, adapter) or {}
    blockers = list(validation_errors)
    if metric.get("status") != "verified":
        blockers.append("Metric adapter is not verified")
    if record.get("evidence_status") != "CONFIRMED":
        blockers.append("Evidence status is not CONFIRMED")
    if not record.get("full_required_scope_checked"):
        blockers.append("Requested scope is incomplete")
    blockers.extend(f"Coverage check incomplete: {check}" for check in missing_checks)
    return {"ticker": record.get("ticker"), "issuer_id": record.get("issuer_id"),
            "metric": record.get("metric"), "scope": record.get("scope"),
            "adapter_status": adapter.get("status"), "metric_status": metric.get("status"),
            "ready_for_classification": not blockers, "required_coverage_checks": checks,
            "completed_coverage_checks": [check for check in checks if coverage.get(check) is True],
            "missing_coverage_checks": missing_checks, "blockers": blockers}
