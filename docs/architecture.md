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

## Why collection is not hidden inside the classifier

Issuer websites change frequently and may require interactive browser actions.
Keeping collection separate lets different AI or automation systems use the
same evidence contract while preventing a transient browser failure from being
misinterpreted as a negative result.

