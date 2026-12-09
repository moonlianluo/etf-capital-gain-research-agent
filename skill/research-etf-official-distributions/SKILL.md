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
   When using the packaged CLI, `etf-research plan` can materialize the same
   adapter rules as a provider-neutral JSON collection plan.
3. Follow the adapter's source priority. Search may locate a source, but only an
   issuer-owned fund page or issuer-hosted file may support the conclusion.
4. Use available browser and document tools to open tabs, expand history,
   inspect pagination, and download relevant PDF, CSV, or Excel files.
5. Capture issuer-native evidence before interpretation: raw label/value, unit,
   date, period, footnote, URL, title, navigation path, and retrieval time.
6. Record the metric's adapter-defined coverage checks and every material
   access failure. Assign every observation an explicit value state. A missing
   ticker, blank, undefined dash, blocked page, or incomplete history is not zero.
7. Run `etf-research research <record.json>` to audit and classify the saved
   evidence. Classify only through a verified metric rule.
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
- `NO` requires `EXPLICIT_ZERO`; `NOT_APPLICABLE`, `NOT_REPORTED`, `MISSING`,
  and `DASH_UNDEFINED` remain `UNKNOWN`.
- `YES` or `NO` requires confirmed evidence, complete adapter-defined coverage,
  and a verified metric adapter. Otherwise return `UNKNOWN` with a useful reason.

For a missing, stale, or disputed adapter, use
`$calibrate-etf-issuer-adapter`.

