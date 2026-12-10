import json
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.request import urlopen
from urllib.error import URLError

from etf_disclosures.api import dispatch, handler_factory


ROOT = Path(__file__).resolve().parents[1]


def test_health():
    status, payload = dispatch("GET", "/health", None, ROOT)
    assert status == 200
    assert payload["status"] == "ok"


def test_http_health_end_to_end():
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler_factory(ROOT))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with urlopen(f"http://127.0.0.1:{server.server_port}/health", timeout=2) as response:
            payload = json.loads(response.read())
        assert response.status == 200
        assert payload["service"] == "etf-distribution-research-worker"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def test_plan_endpoint_uses_adapter():
    status, payload = dispatch("POST", "/v1/plans", {
        "ticker": "IVV", "issuer_id": "ishares",
        "metric": "LONG_TERM_CAPITAL_GAIN", "scope": "YEAR:2025",
    }, ROOT)
    assert status == 200
    assert payload["request"]["ticker"] == "IVV"
    assert "footnotes_checked" in payload["collection"]["required_coverage_checks"]


def test_flourish_endpoint_blocks_non_allowlisted_source():
    called = False

    def collector(source, ticker):
        nonlocal called
        called = True
        return {}

    status, payload = dispatch("POST", "/v1/collect/flourish", {
        "issuer_id": "ishares", "source": "https://attacker.example/internal", "ticker": "IVV",
    }, ROOT, collector)
    assert status == 400
    assert "allowlist" in payload["detail"]
    assert not called


def test_flourish_endpoint_accepts_issuer_embed():
    def collector(source, ticker):
        return {"source": source, "ticker_filter": ticker, "evidence_status": "REVIEW_REQUIRED"}

    status, payload = dispatch("POST", "/v1/collect/flourish", {
        "issuer_id": "ishares", "source": "https://flo.uri.sh/visualisation/123/embed", "ticker": "IVV",
    }, ROOT, collector)
    assert status == 200
    assert payload["ticker_filter"] == "IVV"


def test_flourish_endpoint_reports_upstream_failure():
    def collector(source, ticker):
        raise URLError("connection refused")

    status, payload = dispatch("POST", "/v1/collect/flourish", {
        "issuer_id": "ishares", "source": "https://flo.uri.sh/visualisation/123/embed",
    }, ROOT, collector)
    assert status == 502
    assert payload["error"] == "upstream_unavailable"


def test_research_endpoint_rejects_missing_record():
    status, payload = dispatch("POST", "/v1/research", {}, ROOT)
    assert status == 400
    assert payload["error"] == "invalid_request"


def test_ishares_research_endpoint_rejects_non_ishares_url():
    status, payload = dispatch("POST", "/v1/research/ishares", {
        "url": "https://example.com/ivv", "ticker": "IVV",
        "metric": "ORDINARY_DISTRIBUTION", "scope": "CURRENT_OR_LATEST",
    }, ROOT)
    assert status == 400
    assert "iShares collector" in payload["detail"]


def test_run_endpoint_rejects_unsupported_ticker_before_network():
    status, payload = dispatch("POST", "/v1/run", {
        "ticker": "NOPE", "issuer_id": "ishares",
        "metric": "LONG_TERM_CAPITAL_GAIN", "scope": "CURRENT_OR_LATEST",
    }, ROOT)
    assert status == 400
    assert "Unsupported iShares ticker" in payload["detail"]
