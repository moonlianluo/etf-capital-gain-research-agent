# Architecture

```text
AI, CLI, or future API
          |
          v
research request + issuer registry
          |
          v
browser-capable collector ----> official pages and issuer-hosted files
          |
          v
issuer-native evidence record
          |
          +----> schema validation
          +----> source-domain validation
          +----> coverage audit
          +----> adapter classification
          |
          v
auditable result: YES / NO / UNKNOWN
```

## Boundary between AI and code

The AI handles tasks that require navigation and interpretation: locating a
fund page, opening tabs, inspecting footnotes, downloading files, and recording
raw evidence. Deterministic code handles repeatable safety rules: allowed
domains, required fields, completeness checks, adapter maturity, and final
classification.

## Collector contract

`etf-research plan` converts a ticker, issuer, metric, and scope into a
provider-neutral JSON plan. It carries allowed domains, source priority,
metric maturity, scope-specific coverage, prohibited shortcuts, and the
observation contract. A browser AI, API worker, or human can execute that plan
without moving issuer logic into a model-specific prompt.

`collect-flourish` is the first deterministic collector. It retrieves and
normalizes public issuer-embedded rows, optionally filters a ticker, and always
returns `REVIEW_REQUIRED`; column mapping and footnote review must occur before
the rows become confirmed evidence.

The iShares fund-page collector is the first complete live path. It parses the
official distribution table, filters by requested scope, checks whether visible
date boundaries establish year coverage, creates the evidence record, and runs
the existing audit and classifier. It does not bypass metric maturity.

The optional MCP server exposes planning, iShares research, Flourish collection,
and evidence research as typed tools. The bundled Skill defines their sequence
and the browser-only fallback.

## Local API boundary

The standard-library HTTP worker exposes the same plan, collection, audit, and
classification functions without duplicating business rules. It defaults to
localhost, limits JSON bodies to 1 MB, and applies issuer-domain allowlists to
network collection. It intentionally has no public-deployment authentication;
that belongs in a deployment adapter or gateway.

Each issuer metric defines its own maturity and coverage requirements for
`CURRENT_OR_LATEST`, `YEAR`, and `FULL_AVAILABLE_HISTORY`. The result preserves
a structured finding (`POSITIVE`, `NEGATIVE`, `ZERO`, or `UNKNOWN`) and then derives the
convenience classification (`YES`, `NO`, or `UNKNOWN`).

Observation value states are explicit. `EXPLICIT_ZERO` is the only zero state;
`NOT_APPLICABLE`, `NOT_REPORTED`, `MISSING`, and `DASH_UNDEFINED` cannot support
a negative conclusion.

## Why collection is not hidden inside the classifier

Issuer websites change frequently and may require interactive browser actions.
Keeping collection separate lets different AI or automation systems use the
same evidence contract while preventing a transient browser failure from being
misinterpreted as a negative result.

