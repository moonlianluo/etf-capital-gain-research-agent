# Metric model

The research framework is not limited to capital gains. A request names a
metric, and each issuer adapter explicitly declares which metrics it can
interpret. Unsupported combinations stay unresolved instead of borrowing a
rule from another issuer or field.

Maturity and required coverage belong to each metric, not only to the issuer.
An issuer may therefore have a verified distribution metric while a realized
gain/loss metric remains calibrating. Coverage also changes by requested scope.

## Initial distribution metrics

- `ORDINARY_DISTRIBUTION`
- `SHORT_TERM_CAPITAL_GAIN`
- `LONG_TERM_CAPITAL_GAIN`
- `RETURN_OF_CAPITAL`
- `QUALIFIED_DIVIDEND`
- `REALIZED_GAIN_LOSS`

Not every issuer exposes every metric, and similarly named fields may have
different meanings. The adapter preserves the issuer-native metric and maps it
to a normalized request only after calibration.

## Future modules

The evidence, source, scope, and coverage model can support other first-party
ETF disclosures, including fees, holdings, liquidity statistics, index or
methodology documents, and tax supplements. Each module will need its own
coverage checks and interpretation rules; the project should not reuse
distribution-specific `YES`/`NO` logic for unrelated numeric disclosures.

