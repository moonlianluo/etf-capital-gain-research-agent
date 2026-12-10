import json
from pathlib import Path

from etf_disclosures.engine import load_adapter
from etf_disclosures.ishares import research_ishares_fund_page


ROOT = Path(__file__).resolve().parents[1]
ADAPTER = load_adapter(ROOT / "adapters" / "ishares.json")
HTML = """
<html><h1>iShares Core S&amp;P 500 ETF</h1><section><h2>Distributions</h2>
<table><tr><th>Record Date</th><th>Ex-Date</th><th>Payable Date</th><th>Total Distribution</th><th>Income</th><th>ST Cap Gains</th><th>LT Cap Gains</th><th>Return of Capital</th></tr>
<tr><td>Sep 15, 2026</td><td>Sep 15, 2026</td><td>Sep 18, 2026</td><td>$2.20</td><td>$2.20</td><td>$0.000000</td><td>$0.000000</td><td>$0.000000</td></tr>
<tr><td>Dec 16, 2025</td><td>Dec 16, 2025</td><td>Dec 19, 2025</td><td>$2.41</td><td>$2.41</td><td>$0.000000</td><td>$0.000000</td><td>$0.000000</td></tr>
<tr><td>Sep 16, 2025</td><td>Sep 16, 2025</td><td>Sep 19, 2025</td><td>$1.99</td><td>$1.99</td><td>$0.000000</td><td>$0.000000</td><td>$0.000000</td></tr>
<tr><td>Dec 17, 2024</td><td>Dec 17, 2024</td><td>Dec 20, 2024</td><td>$2.13</td><td>$2.13</td><td>$0.000000</td><td>$0.000000</td><td>$0.000000</td></tr>
</table><p>1 to 4 of 108</p></section></html>
"""


def test_current_ordinary_distribution_runs_end_to_end():
    output = research_ishares_fund_page("https://www.ishares.com/us/products/239726/ivv", "IVV",
                                       "ORDINARY_DISTRIBUTION", "CURRENT_OR_LATEST", ADAPTER, HTML)
    assert output["record"]["evidence_status"] == "CONFIRMED"
    assert output["record"]["observations"][0]["ordinary_distribution"] == 2.2
    assert output["result"]["finding"]["status"] == "POSITIVE"
    assert output["result"]["classification"] == "UNKNOWN"  # metric remains calibrating


def test_year_capital_gain_preserves_values_but_reports_missing_tax_center():
    output = research_ishares_fund_page("https://www.ishares.com/us/products/239726/ivv", "IVV",
                                       "LONG_TERM_CAPITAL_GAIN", "YEAR:2025", ADAPTER, HTML)
    assert len(output["record"]["observations"]) == 2
    assert all(item["value_state"] == "EXPLICIT_ZERO" for item in output["record"]["observations"])
    assert output["record"]["coverage"]["pagination_or_load_more_checked"] is True
    assert output["record"]["coverage"]["issuer_tax_or_distribution_center_checked"] is False
    assert output["audit"]["ready_for_classification"] is False


def test_full_history_detects_hidden_rows():
    output = research_ishares_fund_page("https://www.ishares.com/us/products/239726/ivv", "IVV",
                                       "LONG_TERM_CAPITAL_GAIN", "FULL_AVAILABLE_HISTORY", ADAPTER, HTML)
    assert output["record"]["collector_metadata"]["reported_total_rows"] == 108
    assert output["record"]["coverage"]["pagination_or_load_more_checked"] is False


def test_oldest_visible_year_is_not_assumed_complete():
    output = research_ishares_fund_page("https://www.ishares.com/us/products/239726/ivv", "IVV",
                                       "LONG_TERM_CAPITAL_GAIN", "YEAR:2024", ADAPTER, HTML)
    assert output["record"]["coverage"]["pagination_or_load_more_checked"] is False
