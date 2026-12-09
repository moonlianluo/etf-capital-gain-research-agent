import json
from unittest.mock import patch

from etf_disclosures.collector import collect_flourish_rows, create_research_plan


ADAPTER = {
    "issuer_id": "issuer", "display_name": "Issuer", "status": "calibrating",
    "allowed_domains": ["issuer.example"], "source_priority": ["fund page"],
    "scope_requirements": {"YEAR": "check every row in the year"},
    "prohibited_shortcuts": ["absence is not zero"],
    "metrics": {"LONG_TERM_CAPITAL_GAIN": {
        "status": "calibrating", "native_metric": "CAPITAL_GAIN_DISTRIBUTION",
        "classification_rule": {"numeric_fields": ["lt_capital_gain"], "explicit_zero_means_no": True},
        "coverage_by_scope": {"CURRENT_OR_LATEST": ["fund_page_checked"],
                              "YEAR": ["fund_page_checked", "footnotes_checked"],
                              "FULL_AVAILABLE_HISTORY": ["fund_page_checked", "ticker_history_checked"]},
    }},
}


def test_plan_is_provider_neutral_and_scope_aware():
    plan = create_research_plan(" test ", "issuer", "LONG_TERM_CAPITAL_GAIN", "YEAR:2025", ADAPTER)
    assert plan["request"]["ticker"] == "TEST"
    assert plan["collection"]["required_coverage_checks"] == ["footnotes_checked", "fund_page_checked"]
    assert plan["adapter"]["metric_status"] == "calibrating"


def test_plan_rejects_unsupported_metric():
    try:
        create_research_plan("TEST", "issuer", "RETURN_OF_CAPITAL", "YEAR:2025", ADAPTER)
    except ValueError as error:
        assert "not supported" in str(error)
    else:
        raise AssertionError("unsupported metric should fail")


def test_flourish_collector_filters_ticker_and_stays_review_required():
    fund = 'Example ETF (<a href="https://issuer.example/test"><b>TEST</b></a>)'
    other = 'Other ETF (<a href="https://issuer.example/other"><b>OTHR</b></a>)'
    payload = {"rows": [{"columns": [fund, "0.1"]}, {"columns": [other, "0.2"]}]}
    html = f'<title>Final gains</title><script>_Flourish_data = {json.dumps(payload)};</script>'
    with patch("etf_disclosures.collector.load_source", return_value=html):
        result = collect_flourish_rows("https://issuer.example/embed", "test")
    assert result["match_count"] == 1
    assert result["rows"][0]["ticker"] == "TEST"
    assert result["evidence_status"] == "REVIEW_REQUIRED"
