---
name: research-etf-distributions
description: Research or audit ETF distribution information from first-party issuer pages and files, including ordinary distributions, short- and long-term capital gains, return of capital, and issuer-defined realized gain/loss. Use for ticker-level or batch questions with a defined period; not for tax estimates, forecasts, or investment recommendations.
---

# Research ETF Distributions

Return a scope-limited finding with direct first-party sources and explicit
coverage gaps. Never force a definitive answer.

## Inputs

Identify the ticker, requested metric, and scope: `CURRENT_OR_LATEST`,
`YEAR:<YYYY>`, or `FULL_AVAILABLE_HISTORY`. If scope is absent, use
`CURRENT_OR_LATEST` and disclose that assumption.

## Workflow

1. If the `etf_distribution_research` tools are available, call `research_ticker`
   for a supported ticker. Use `create_plan` before browser-based collection
   when automatic resolution is unsupported. For a supplied iShares URL, call `research_ishares`; for an
   issuer-embedded Flourish table, use `collect_flourish`. Submit manually
   collected records to `research_evidence`.
2. Without those tools, use available web/browser tools to resolve the fund and
   issuer, then inspect issuer-owned fund pages and issuer-hosted files. Search
   results may locate evidence but cannot be the evidence.
3. Preserve issuer-native labels, values, units, dates, period, direct URL,
   page title, nearby footnotes, and all material access failures.
4. Check every source and coverage item required by the requested scope. For
   full history, inspect pagination, load-more controls, downloads, footnotes,
   and ticker or fund-structure changes.
5. Distinguish `EXPLICIT_VALUE`, `EXPLICIT_ZERO`, `NOT_APPLICABLE`,
   `NOT_REPORTED`, `MISSING`, and `DASH_UNDEFINED`. Only an explicit zero may
   support a negative conclusion.
6. Treat a tool's `classification` as the normalized conclusion and its
   `finding` as the observed data. If the metric adapter is not verified or
   required coverage is incomplete, report `UNKNOWN` even when a positive or
   zero finding is visible.

## Output

Report ticker and fund, metric and exact scope, finding with raw observations,
classification and confidence, metric maturity, direct official sources,
completed and missing coverage, and review reasons. State that the result is
issuer-published research information, not tax or investment advice.
