# Product definition

## Problem

General-purpose AI assistants are unreliable at fund-level ETF distribution
research. They may stop at search results, fail to enter dynamic issuer pages,
miss tabs or downloads, confuse distribution types, or infer zero from missing
information. Their final answers often lack enough evidence to reproduce the
research.

## Purpose

Provide AI systems and researchers with issuer-specific guidance and an
auditable evidence model for collecting complete, first-party ETF distribution
information.

## Primary user outcome

Given ETF tickers, a metric, and a time scope, return:

- a scope-limited answer;
- issuer-native observations;
- direct official sources;
- an explicit coverage audit;
- a normalized conclusion when justified;
- unresolved access or interpretation problems.

## Users

- A person who installs the skill in a browser-capable AI.
- A developer who submits evidence records to the Python package or a future
  service API.
- A research team that reviews, corrects, and calibrates issuer adapters.

## Non-goals

- Predicting future distributions.
- Calculating an investor's tax liability.
- Recommending funds.
- Treating aggregators, snippets, or model memory as primary evidence.

## Success criteria

1. Every conclusion traces to issuer-owned evidence.
2. Missing or inaccessible information never silently becomes zero.
3. The output states exactly which period was checked.
4. Coverage gaps are visible and actionable.
5. Different issuer definitions remain distinguishable after normalization.
6. A corrected research path becomes a reusable adapter and regression case.

