# ETF Distribution Research Agent

[![tests](https://github.com/moonlianluo/etf-capital-gain-research-agent/actions/workflows/test.yml/badge.svg)](https://github.com/moonlianluo/etf-capital-gain-research-agent/actions/workflows/test.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Status: beta](https://img.shields.io/badge/status-beta-orange.svg)](#project-status)

An evidence-first research harness for ETF distributions. It collects issuer
data, records what was actually checked, and refuses to turn missing or blocked
information into a zero.

The repository includes a Python engine, issuer adapters, live collectors, a
local HTTP API, MCP tools, and an installable ChatGPT/Codex skill.

## Why this exists

ETF distribution research is harder than finding a number in a search result.
The relevant value may sit behind pagination, a download, an embedded
visualization, or a footnote. Similar labels can also mean different things:
income, realized gain/loss, and capital-gain distributions are not
interchangeable.

This project keeps the source evidence separate from the final classification.
Every result carries its scope, raw observations, source URLs, coverage checks,
adapter maturity, and reasons for review.

## What works today

| Capability | Status |
| --- | --- |
| iShares fund-page distribution tables | Live |
| iShares Capital Gains Center and Flourish embeds | Live |
| Automatic ticker resolution | IVV and BDVL |
| Evidence validation and coverage audit | Live |
| `YES / NO / UNKNOWN` classification | Live for verified metric rules |
| CLI and local JSON API | Live |
| MCP tools for ChatGPT and Codex | Live |
| Installable Skill/Plugin package | Live |
| Vanguard adapter | Calibrating |
| BondBloxx adapter | Draft |
| Hosted web application | Planned |

The collectors can produce confirmed issuer evidence while a normalized result
remains `UNKNOWN`. The usual cause is a metric rule awaiting golden-case review.

## Quick start

```powershell
git clone https://github.com/moonlianluo/etf-capital-gain-research-agent.git
cd etf-capital-gain-research-agent
python -m pip install -e ".[dev]"
```

Run the supported-ticker research path:

```powershell
etf-research run IVV `
  --metric LONG_TERM_CAPITAL_GAIN `
  --scope CURRENT_OR_LATEST
```

The command resolves IVV, reads the official iShares distribution table,
checks the calibrated Capital Gains Center embeds, builds an evidence record,
and runs the audit and classifier.

Example summary from the documented live forward test:

```json
{
  "evidence_status": "CONFIRMED",
  "coverage": {
    "fund_page_checked": true,
    "issuer_tax_or_distribution_center_checked": true,
    "footnotes_checked": true
  },
  "finding": "ZERO",
  "classification": "UNKNOWN"
}
```

The iShares long-term capital-gain rule is still `calibrating`, so the engine
preserves the explicit zero finding without promoting it to a final `NO`.

## How it fits together

```text
User or AI client
       |
       +-- CLI / JSON API / MCP
       |
       v
Research plan + issuer adapter
       |
       v
Official-source collectors
       |
       v
Evidence record
       |
       +-- schema and domain validation
       +-- scope-specific coverage audit
       +-- metric maturity check
       |
       v
Finding + YES / NO / UNKNOWN + audit trail
```

The Skill tells an AI how to conduct the research. MCP exposes controlled tools
that call the Python harness. The harness owns collection, validation, coverage,
and classification rules. The Plugin packages the Skill and local MCP
configuration for ChatGPT/Codex installation.

## CLI

| Command | Purpose |
| --- | --- |
| `etf-research run` | Resolve a supported ticker and execute issuer research |
| `etf-research plan` | Create a provider-neutral collection plan |
| `etf-research research-ishares` | Research a supplied iShares fund URL |
| `etf-research collect-flourish` | Collect an allowlisted Flourish embed |
| `etf-research research` | Audit and classify an evidence record |
| `etf-research validate` | Validate an evidence record |
| `etf-research serve` | Start the local JSON API on `127.0.0.1:8787` |

See the [user guide](docs/user-guide.md) and [API reference](docs/api.md) for
request examples.

## ChatGPT and Codex

Build the plugin archive:

```powershell
python scripts/build_plugin_zip.py
```

The output is written to:

```text
dist/etf-distribution-research-plugin.zip
```

For local MCP tools, install the MCP extra:

```powershell
python -m pip install -e ".[mcp]"
```

The MCP server exposes:

- `research_ticker`
- `create_plan`
- `research_ishares`
- `collect_flourish`
- `research_evidence`

The bundled Skill also has a browser-only fallback. It can guide research when
MCP is unavailable, but deterministic audit and classification require the
Python tools. Installation and deployment options are covered in the
[ChatGPT/Codex plugin guide](docs/chatgpt-plugin.md).

## Evidence rules

Observations use explicit value states:

- `EXPLICIT_VALUE`
- `EXPLICIT_ZERO`
- `NOT_APPLICABLE`
- `NOT_REPORTED`
- `MISSING`
- `DASH_UNDEFINED`

Only `EXPLICIT_ZERO` may support a negative conclusion. Search snippets and
third-party aggregators can help locate a source, but they cannot confirm a
result. A definitive classification also requires confirmed evidence, complete
coverage for the requested scope, and a verified metric rule.

Research scopes are:

- `CURRENT_OR_LATEST`
- `YEAR:YYYY`
- `FULL_AVAILABLE_HISTORY`

Results never extend beyond their stated scope.

## Add an issuer or ticker

Issuer logic lives in `adapters/`. Each metric defines its native field,
maturity, negative rule, allowed domains, and required coverage by scope.

To add an issuer:

1. Copy `adapters/template.json`.
2. Document the official source hierarchy and native metric.
3. Add ordinary and edge-case fixtures.
4. Keep the metric `draft` or `calibrating` until reviewed cases support
   promotion to `verified`.

Supported iShares ticker mappings live in `adapters/ishares-funds.json`. The
resolver accepts only listed tickers; unknown tickers return an error.

## Project status

This is a v0.3 beta. The complete IVV current-period path has been tested live
against the official iShares fund page and Capital Gains Center embeds. The
test is documented in
[Automatic IVV forward test](docs/forward-test-ivv-automatic.md).

The next milestone is a reviewed golden-case suite covering positive, zero,
ambiguous, paginated, inaccessible, and fund-history cases. Those cases will
determine which iShares metrics can move from `calibrating` to `verified`.
After that, the same workflow will be applied to a second issuer.

## Repository layout

```text
adapters/                 issuer rules and supported ticker mappings
docs/                     architecture, usage, API, and forward tests
examples/                 evidence-record examples
plugins/                  installable ChatGPT/Codex plugin
schemas/                  JSON schemas
scripts/                  packaging and live smoke tests
skill/                    source research and calibration skills
src/etf_disclosures/      collectors, engine, API, CLI, and MCP server
tests/                    behavioral and protocol tests
```

## Development

```powershell
python -m pip install -e ".[dev]"
python -m pytest -q
python scripts/live_mcp_smoke.py
```

Contributions that change interpretation or negative rules should include
first-party evidence and regression cases. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Disclaimer

This project reports issuer-published information. It does not provide tax,
legal, or investment advice, and it does not forecast future distributions.

## License

MIT. See [LICENSE](LICENSE).
