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

