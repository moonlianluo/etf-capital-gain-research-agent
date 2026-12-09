# Forward test: IVV distributions for 2025

Test date: 2026-12-09

## Request

Research iShares Core S&P 500 ETF (`IVV`) long-term capital-gain distributions
for `YEAR:2025` using issuer-owned evidence.

## What the official fund page exposed

The IVV fund page included a Distributions table with these fields:

- Record Date
- Ex-Date
- Payable Date
- Total Distribution
- Income
- ST Cap Gains
- LT Cap Gains
- Return of Capital

The visible table contained four 2025 rows followed by 2024 rows. It also
reported 107 total records, pagination across 11 pages, and a `Show More`
control. This confirms that full-history research must explicitly handle table
pagination even when a single-year request can be bounded by visible dates.

Official fund page:
https://www.ishares.com/us/products/239726/ivv

## Additional official source

iShares also maintains a separate capital-gains page with interactive content:
https://www.ishares.com/us/capital-gains-distributions

The first pass confirmed that the page exists but did not fully extract its
iframe content or inspect the issuer-hosted distribution schedule download.

## Outcome

The saved evidence remains `REVIEW_REQUIRED` and the normalized classification
remains `UNKNOWN`. The four visible 2025 fund-page rows are useful evidence, but
the issuer adapter is still calibrating and the source hierarchy has not been
fully checked.

## Framework changes supported by this test

1. Keep metric-specific rules rather than a single capital-gain rule.
2. Track fund page, tax center, pagination, downloads, and footnotes separately.
3. Preserve an incomplete official-source investigation without forcing a
   negative conclusion.
4. Distinguish ordinary income, ST gains, LT gains, and return of capital even
   when they appear in one table.

## Positive companion case

The same official capital-gains page embeds a Flourish visualization titled
`2026 final mid-year cap gains`. Its public data object contains a positive
BDVL row: ST capital gain `0.039932`, LT capital gain `0.183738`, and total
capital gain `0.223670` per share. This is retained as a positive calibration
candidate rather than a verified result until its fund page and footnotes are
cross-checked.

The BDVL fund page was subsequently cross-checked and showed the same
2026-06-15 values: ST `0.039932`, LT `0.183738`, and total `0.223670`. It also
showed a positive 2025 distribution and disclosed that the product operated as
an open-end mutual fund before 2025-09-12. This creates an additional
full-history requirement: predecessor product structures and ticker histories
must be recorded rather than silently treated as ordinary ETF history.

