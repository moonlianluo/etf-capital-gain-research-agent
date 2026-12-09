---
name: calibrate-etf-issuer-adapter
description: Create, review, or repair an issuer adapter for ETF distribution research when a website is unsupported, changed, or producing disputed results. Use for source hierarchy, field interpretation, navigation, and golden-case calibration; not for ordinary ticker lookups.
---

# Calibrate an ETF Issuer Adapter

Turn a corrected first-party research path into reusable issuer knowledge. Do
not promote an adapter merely because a plausible page was found.

## Calibration card

For each case, record:

- ticker, fund name, and issuer;
- exact official URL and page or file title;
- navigation actions, tabs, pagination, and downloads;
- research scope and reporting period;
- raw labels, values, units, dates, and nearby footnotes;
- alternative official sources and any conflict;
- proposed native metric, metric-level maturity, per-scope coverage, and
  classification rule;
- unresolved questions and proposed adapter change.

## Maturity

- `draft`: source path or metric is not approved.
- `calibrating`: at least one path has been reviewed, but edge behavior is not
  established.
- `verified`: an ordinary case and a positive, negative, or ambiguous edge case
  demonstrate the rule and are locked as regression cases.
- `deprecated`: the issuer site or definition changed and the rule is unsafe.

## Review loop

1. Work on no more than three representative cases at once.
2. Present the calibration cards before changing the adapter's interpretation.
3. Accept corrections such as wrong page, wrong field, wrong period,
   incomplete history, wrong interpretation, or non-official source.
4. Update the adapter and behavioral fixture only after approval.
5. Run validation, audit, and classification tests. Confirm that missing or
   blocked evidence still returns `UNKNOWN`.

Never encode an unverified user recollection as official evidence. It may guide
which case to investigate, but the adapter must document the issuer-owned
source and the approved interpretation.

Promote metrics independently. Do not mark every metric verified because one
issuer path works. Define how explicit zero differs from a dash, missing value,
not-reported value, and not-applicable value before allowing `NO`.

