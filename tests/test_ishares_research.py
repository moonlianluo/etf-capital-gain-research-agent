import json
from pathlib import Path

from etf_disclosures.engine import load_adapter
from etf_disclosures.ishares_research import CENTER_URL, research_ishares_ticker, resolve_ishares_ticker


ROOT = Path(__file__).resolve().parents[1]
ADAPTER = load_adapter(ROOT / "adapters" / "ishares.json")
REGISTRY = json.loads((ROOT / "adapters" / "ishares-funds.json").read_text(encoding="utf-8"))
FUND_HTML = """
<h1>iShares Core S&amp;P 500 ETF</h1><table>
<tr><th>Record Date</th><th>Income</th><th>ST Cap Gains</th><th>LT Cap Gains</th><th>Return of Capital</th></tr>
<tr><td>Sep 15, 2026</td><td>$2.20</td><td>$0.000000</td><td>$0.000000</td><td>$0.000000</td></tr>
<tr><td>Dec 16, 2025</td><td>$2.41</td><td>$0.000000</td><td>$0.000000</td><td>$0.000000</td></tr>
</table><p>1 to 2 of 108</p>
"""
CENTER_HTML = '<iframe src="https://flo.uri.sh/visualisation/999/embed"></iframe>'
EMBED_HTML = '<title>2026 final year-end cap gains</title><script>_Flourish_data = {"rows":[{"columns":["Other ETF (OTHR)","0.1"]}]};</script>'


def fetcher(url):
    if url == CENTER_URL:
        return CENTER_HTML
    if "flo.uri.sh" in url:
        return EMBED_HTML
    return FUND_HTML


def test_supported_ticker_resolves_without_user_url():
    assert resolve_ishares_ticker("ivv", REGISTRY)["fund_url"].endswith("/ivv")


def test_unknown_ticker_is_explicitly_unsupported():
    try:
        resolve_ishares_ticker("NOPE", REGISTRY)
    except ValueError as error:
        assert "Unsupported" in str(error)
    else:
        raise AssertionError("unsupported ticker should fail")


def test_capital_gain_center_completes_coverage_without_treating_absence_as_zero():
    output = research_ishares_ticker("IVV", "LONG_TERM_CAPITAL_GAIN", "CURRENT_OR_LATEST",
                                     ADAPTER, REGISTRY, fetcher)
    record = output["record"]
    assert record["coverage"]["issuer_tax_or_distribution_center_checked"] is True
    assert record["full_required_scope_checked"] is True
    assert record["observations"][0]["value_state"] == "EXPLICIT_ZERO"
    center = record["collector_metadata"]["capital_gains_center"]
    assert center["ticker_matches"] == []
    assert center["absence_is_zero"] is False
    assert output["result"]["finding"]["status"] == "ZERO"
    assert output["result"]["classification"] == "UNKNOWN"  # metric is calibrating


def test_missing_year_archive_stays_review_required():
    output = research_ishares_ticker("IVV", "LONG_TERM_CAPITAL_GAIN", "YEAR:2025",
                                     ADAPTER, REGISTRY, fetcher)
    assert output["record"]["coverage"]["issuer_tax_or_distribution_center_checked"] is False
    assert output["record"]["evidence_status"] == "REVIEW_REQUIRED"


def test_center_failure_uses_calibrated_embed_seeds():
    adapter = {**ADAPTER, "capital_gains_center": {
        "known_embeds": ["https://flo.uri.sh/visualisation/999/embed"],
        "seed_verified_at": "2026-12-10",
    }}

    def failing_center_fetch(url):
        if url == CENTER_URL:
            raise OSError("center timeout")
        return fetcher(url)

    output = research_ishares_ticker("IVV", "LONG_TERM_CAPITAL_GAIN", "CURRENT_OR_LATEST",
                                     adapter, REGISTRY, failing_center_fetch, refresh_center=True)
    center = output["record"]["collector_metadata"]["capital_gains_center"]
    assert center["discovery_mode"] == "adapter_seed"
    assert center["center_fetch_error"] == "center timeout"
    assert output["record"]["coverage"]["issuer_tax_or_distribution_center_checked"] is True
