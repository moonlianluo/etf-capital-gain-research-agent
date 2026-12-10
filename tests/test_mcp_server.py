import asyncio

from mcp import Client

from etf_disclosures.mcp_server import mcp


def test_mcp_discovers_tools_and_calls_plan():
    async def scenario():
        async with Client(mcp) as client:
            tools = await client.list_tools()
            assert {tool.name for tool in tools.tools} == {
                "collect_flourish", "create_plan", "research_evidence", "research_ishares", "research_ticker"
            }
            result = await client.call_tool("create_plan", {
                "ticker": "IVV", "issuer_id": "ishares",
                "metric": "LONG_TERM_CAPITAL_GAIN", "scope": "YEAR:2025",
            })
            assert result.structured_content["request"]["ticker"] == "IVV"

    asyncio.run(scenario())
