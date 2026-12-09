---
name: research-etf-official-distributions
description: Research ETF distribution information from issuer-owned fund pages and files, including capital-gain distributions and issuer-defined realized gain/loss. Use for ticker-level lookups, batch comparisons, full-history research, and evidence audits; not for tax estimates or fund recommendations.
---

# Research ETF Official Distributions

Produce a scope-limited, auditable answer from first-party issuer evidence. The
goal is complete research, not a forced `YES` or `NO`.

## Required inputs

- ETF ticker or ticker list
- Metric being researched
- Scope: `CURRENT_OR_LATEST`, `YEAR:<YYYY>`, or `FULL_AVAILABLE_HISTORY`

If scope is missing, use `CURRENT_OR_LATEST` and disclose the assumption. Ask
for clarification only when the requested metric cannot be reasonably inferred.

## Workflow

1. Resolve the ticker, fund name, and issuer from an issuer-owned source.
2. Load the matching adapter in `../../../adapters/`. If none exists, organize
   evidence with `template.json`, but keep the result `UNKNOWN`.
3. Follow the adapter's source priority. Search may locate a source, but only an
   issuer-owned fund page or issuer-hosted file may support the conclusion.
4. Use available browser and document tools to open tabs, expand history,
   inspect pagination, and download relevant PDF, CSV, or Excel files.
5. Capture issuer-native evidence before interpretation: raw label/value, unit,
   date, period, footnote, URL, title, navigation path, and retrieval time.
6. Record coverage checks and every material access failure. A missing ticker,
   blank, undefined dash, blocked page, or incomplete history is not zero.
7. Validate and audit the evidence record with the project CLI. Classify only
   through the verified adapter rule.
8. Report the answer, exact scope, evidence status, adapter status, direct
   official links, raw observations, coverage gaps, and review reasons.

## Modes

- **Lookup:** one ticker and one defined period.
- **Batch:** apply the same metric and scope to multiple tickers; preserve
  per-issuer definitions in the comparison.
- **Full history:** check every accessible page, download, hidden row, relevant
  footnote, and known ticker-history segment.
- **Audit:** inspect an existing answer for source quality, scope overreach,
  missing coverage, and unsupported negative conclusions.

## Non-negotiable interpretation rules

- Do not equate a realized-gain field with a capital-gain distribution unless
  the issuer adapter explicitly defines that relationship.
- Do not claim a historical absence from a current-period lookup.
- Do not replace inaccessible first-party evidence with an aggregator and call
  the result confirmed.
- `YES` or `NO` requires confirmed evidence, complete requested scope, and a
  verified adapter. Otherwise return `UNKNOWN` with a useful reason.

For a missing, stale, or disputed adapter, use
`$calibrate-etf-issuer-adapter`.

