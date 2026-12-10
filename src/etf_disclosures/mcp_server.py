from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from mcp.server import MCPServer

from .api import dispatch
from .collector import create_research_plan
from .engine import audit_record, classify_record, load_adapter
from .ishares import research_ishares_fund_page
from .ishares_research import load_fund_registry, research_ishares_ticker

ROOT = Path(__file__).resolve().parents[2]


def _adapter(issuer_id: str) -> dict[str, Any]:
    path = ROOT / "adapters" / f"{issuer_id}.json"
    if not path.is_file():
        raise ValueError(f"Unknown issuer adapter: {issuer_id}")
    return load_adapter(path)


def build_server() -> MCPServer:
    server = MCPServer(
        "ETF Distribution Research",
        instructions="Use first-party issuer evidence. Never turn missing, blocked, or undefined data into zero.",
    )

    @server.tool()
    def create_plan(ticker: str, issuer_id: str, metric: str,
                    scope: str = "CURRENT_OR_LATEST") -> dict[str, Any]:
        """Create an issuer-aware plan before researching an ETF distribution metric."""
        return create_research_plan(ticker, issuer_id, metric, scope, _adapter(issuer_id))

    @server.tool()
    def research_ishares(url: str, ticker: str, metric: str,
                         scope: str = "CURRENT_OR_LATEST") -> dict[str, Any]:
        """Collect an iShares fund distribution table and run audit and classification."""
        return research_ishares_fund_page(url, ticker, metric, scope, _adapter("ishares"))

    @server.tool()
    def research_ticker(ticker: str, metric: str, scope: str = "CURRENT_OR_LATEST",
                        issuer_id: str = "ishares") -> dict[str, Any]:
        """Resolve a supported ticker, collect issuer sources, and return evidence, audit, and result."""
        if issuer_id != "ishares":
            raise ValueError("Automated ticker research currently supports only issuer_id=ishares")
        registry = load_fund_registry(ROOT / "adapters" / "ishares-funds.json")
        return research_ishares_ticker(ticker, metric, scope, _adapter("ishares"), registry)

    @server.tool()
    def collect_flourish(source: str, issuer_id: str = "ishares",
                         ticker: str | None = None) -> dict[str, Any]:
        """Collect an allowlisted issuer Flourish embed; output remains review-required."""
        status, payload = dispatch("POST", "/v1/collect/flourish",
                                   {"source": source, "issuer_id": issuer_id, "ticker": ticker}, ROOT)
        if status != 200:
            raise ValueError(payload.get("detail", payload.get("error", "collection failed")))
        return payload

    @server.tool()
    def research_evidence(record: dict[str, Any]) -> dict[str, Any]:
        """Audit and classify a completed issuer evidence record."""
        adapter = _adapter(str(record.get("issuer_id", "")))
        return {"audit": audit_record(record, adapter), "result": classify_record(record, adapter)}

    return server


mcp = build_server()


def main() -> None:
    transport = os.getenv("ETF_RESEARCH_MCP_TRANSPORT", "stdio")
    if transport == "streamable-http":
        mcp.run(transport=transport, host=os.getenv("ETF_RESEARCH_MCP_HOST", "127.0.0.1"),
                port=int(os.getenv("ETF_RESEARCH_MCP_PORT", "8788")),
                json_response=True, stateless_http=True)
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
