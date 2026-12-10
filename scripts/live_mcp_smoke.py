from __future__ import annotations

import asyncio
import json

from mcp import Client

from etf_disclosures.mcp_server import mcp


async def main() -> None:
    async with Client(mcp) as client:
        response = await client.call_tool("research_ishares", {
            "url": "https://www.ishares.com/us/products/239726/ivv",
            "ticker": "IVV",
            "metric": "ORDINARY_DISTRIBUTION",
            "scope": "CURRENT_OR_LATEST",
        })
        result = response.structured_content
        print(json.dumps({
            "ticker": result["record"]["ticker"],
            "evidence_status": result["record"]["evidence_status"],
            "finding": result["result"]["finding"]["status"],
            "classification": result["result"]["classification"],
            "ready_for_classification": result["audit"]["ready_for_classification"],
        }))


if __name__ == "__main__":
    asyncio.run(main())
