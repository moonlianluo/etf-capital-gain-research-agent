from etf_disclosures.engine import audit_record, classify_record, validate_record


ADAPTER = {
    "issuer_id": "test-issuer",
    "status": "verified",
    "allowed_domains": ["issuer.example"],
    "metrics": {
        "LONG_TERM_CAPITAL_GAIN": {
            "native_metric": "CAPITAL_GAIN_DISTRIBUTION",
            "classification_rule": {
                "numeric_fields": ["lt_capital_gain"],
                "explicit_zero_means_no": True,
            },
        }
    },
}


def record(**overrides):
    value = {
        "ticker": "TEST",
        "issuer_id": "test-issuer",
        "metric": "LONG_TERM_CAPITAL_GAIN",
        "scope": "YEAR:2025",
        "evidence_status": "CONFIRMED",
        "full_required_scope_checked": True,
        "coverage": {
            "fund_page_checked": True,
            "issuer_tax_or_distribution_center_checked": True,
            "pagination_or_load_more_checked": True,
            "downloads_checked": True,
            "footnotes_checked": True,
        },
        "observations": [{"raw_label": "ST/LT", "raw_value": "0/0", "period": "2025", "st_capital_gain": 0, "lt_capital_gain": 0}],
        "sources": [{"url": "https://issuer.example/fund/test"}],
    }
    value.update(overrides)
    return value


def test_explicit_complete_zero_can_classify_no():
    assert classify_record(record(), ADAPTER)["classification"] == "NO"


def test_positive_native_value_classifies_yes():
    observations = [{"raw_label": "ST/LT", "raw_value": "0/0.1", "period": "2025", "st_capital_gain": 0, "lt_capital_gain": 0.1}]
    assert classify_record(record(observations=observations), ADAPTER)["classification"] == "YES"


def test_incomplete_scope_stays_unknown():
    assert classify_record(record(full_required_scope_checked=False), ADAPTER)["classification"] == "UNKNOWN"


def test_unverified_adapter_stays_unknown():
    adapter = {**ADAPTER, "status": "calibrating"}
    assert classify_record(record(), adapter)["classification"] == "UNKNOWN"


def test_third_party_source_is_rejected():
    errors = validate_record(record(sources=[{"url": "https://example.com/estimate"}]), ADAPTER)
    assert any("outside adapter allowed_domains" in error for error in errors)


def test_unsupported_metric_is_rejected():
    errors = validate_record(record(metric="HOLDINGS"), ADAPTER)
    assert "Metric is not supported by this issuer adapter" in errors


def test_absence_is_not_zero():
    result = classify_record(record(observations=[]), ADAPTER)
    assert result["classification"] == "UNKNOWN"


def test_audit_names_missing_browser_checks():
    value = record(coverage={"fund_page_checked": True})
    result = audit_record(value, ADAPTER)
    assert not result["ready_for_classification"]
    assert "downloads_checked" in result["missing_coverage_checks"]

