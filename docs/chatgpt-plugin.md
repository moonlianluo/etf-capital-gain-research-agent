# ChatGPT and Codex plugin

The repository includes a portable skills plugin at
`plugins/etf-distribution-research`. It supports two modes.

## Skill-only mode

Build the uploadable archive:

```powershell
python scripts/build_plugin_zip.py
```

The ZIP contains `plugin.json` at its root and a focused skill under `skills/`.
When installed on a surface with browser tools, the skill can perform the
first-party research workflow without the Python service. It must report
coverage gaps and cannot run the deterministic classifier unless the MCP tools
are connected.

Standalone skills are supported in the ChatGPT desktop app, while plugin-
bundled skills are the portable path across supported ChatGPT and Codex
surfaces. See the official [Build skills guide](https://learn.chatgpt.com/docs/build-skills).

## Local MCP mode

Install the project and MCP extra:

```powershell
python -m pip install -e ".[mcp]"
```

The compatibility manifest starts the server with:

```powershell
python -m etf_disclosures.mcp_server
```

It exposes `research_ticker`, `create_plan`, `research_ishares`,
`collect_flourish`, and `research_evidence`. The repo marketplace at `.agents/plugins/marketplace.json`
makes the plugin discoverable in supported local ChatGPT desktop/Codex clients.

For ChatGPT on the web, run the MCP server with Streamable HTTP on trusted
infrastructure or connect a private instance through Secure MCP Tunnel. Do not
expose the unauthenticated development server directly to the public internet.
OpenAI documents custom MCP connections in its
[custom MCP server guide](https://developers.openai.com/api/docs/guides/custom-mcp-server).

## Streamable HTTP development mode

```powershell
$env:ETF_RESEARCH_MCP_TRANSPORT="streamable-http"
python -m etf_disclosures.mcp_server
```

The default endpoint is `http://127.0.0.1:8788/mcp`. This is for local testing;
production deployment needs HTTPS, authentication, rate limiting, logging, and
an explicit outbound-network policy.
