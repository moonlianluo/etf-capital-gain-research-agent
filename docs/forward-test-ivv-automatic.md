# Automatic IVV forward test — 2026-12-10

## Request

```text
ticker: IVV
metric: LONG_TERM_CAPITAL_GAIN
scope: CURRENT_OR_LATEST
```

No fund URL was supplied.

## Observed path

1. The supported-ticker registry resolved IVV to its official iShares page.
2. The collector parsed the latest official distribution row and preserved the
   issuer's explicit `$0.000000` long-term capital-gain value.
3. The Capital Gains Center adapter supplied three official Flourish endpoints,
   verified on 2026-12-10. They were fetched concurrently.
4. Two tables were final 2026 tables; no embed fetch failed.
5. IVV's absence from those tables was recorded only as supporting context. It
   was not converted into zero; the explicit fund-page value supplied the zero.

## Result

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

The normalized classification remains `UNKNOWN` because the iShares
`LONG_TERM_CAPITAL_GAIN` metric adapter is still `calibrating`. This forward
test proves the collection and coverage path; it does not by itself authorize
promotion to `verified`.
