# ETF Official Distribution Research Agent

General-purpose AI assistants often stop at search snippets, miss hidden
distribution tables, fail to open issuer documents, or interpret missing
information as zero. This project gives AI systems issuer-specific navigation
guidance, completeness checks, and evidence-preserving outputs for researching
ETF distributions from first-party sources.

Its initial focus is capital-gain information: short-term and long-term capital
gain distributions and issuer-defined realized gain/loss fields. It can later
support ordinary income, return of capital, qualified-dividend information, and
distribution calendars without weakening the evidence rules.

## Problem and purpose

The hard part is rarely calculating whether a number is positive. The hard
part is finding the correct fund-level page or issuer-hosted file, opening
dynamic tabs and downloads, checking the complete requested period, preserving
the issuer's terminology, and refusing to turn an access failure into a zero.

The agent therefore has two jobs:

1. Help a browser-capable AI collect complete first-party evidence using an
   issuer adapter.
2. Use deterministic code to validate, audit, normalize, and report the saved
   evidence.

It is a research protocol and evidence engine, not a tax estimator, investment
recommendation system, or capital-gain forecast.

## How it works

```text
research request
      |
      v
issuer adapter -> official-source investigation -> coverage check -> evidence record
                                                   |
                                                   v
                                          validation + classification
                                                   |
                                                   v
                                   YES / NO / UNKNOWN + audit trail
```

The framework keeps two layers distinct:

1. **Issuer-native evidence** — the exact label, value, unit, date, period,
   source URL, and nearby notes found on an official issuer page or file.
2. **Normalized conclusion** — a classification produced only when a verified
   issuer adapter and complete evidence support it.

## Quick start

```powershell
python -m pip install -e ".[dev]"
etf-research validate examples/ishares-confirmed.json
etf-research plan IVV --issuer ishares --metric LONG_TERM_CAPITAL_GAIN --scope YEAR:2025
etf-research run IVV --metric LONG_TERM_CAPITAL_GAIN --scope CURRENT_OR_LATEST
etf-research classify examples/ishares-confirmed.json
etf-research audit examples/ishares-confirmed.json
etf-research research examples/ishares-confirmed.json
etf-research extract-flourish https://flo.uri.sh/visualisation/30160034/embed
etf-research normalize-flourish https://flo.uri.sh/visualisation/30160034/embed
etf-research collect-flourish https://flo.uri.sh/visualisation/30160034/embed --ticker BDVL
etf-research research-ishares https://www.ishares.com/us/products/239726/ivv --ticker IVV --metric ORDINARY_DISTRIBUTION
etf-research serve
python scripts/build_plugin_zip.py
python -m pytest -q
```

Most CLI commands are offline. `collect-flourish` retrieves a public embed and
`research-ishares` runs one supported official fund-page path end to end;
unsupported sites still require a browser agent or human collection step.
`plan` produces a provider-neutral job contract that can be given to ChatGPT,
Claude, Codex, or a custom API worker. The engine then validates, audits, and
classifies the returned record. See [the user guide](docs/user-guide.md).

The local API exposes automatic supported-ticker research, plan creation, allowlisted Flourish collection, and
evidence research at `http://127.0.0.1:8787`. See [the API guide](docs/api.md).
The installable ChatGPT/Codex Skill + MCP package is described in
[the plugin guide](docs/chatgpt-plugin.md).

## Research scopes

- `CURRENT_OR_LATEST` — the latest relevant official period only.
- `YEAR:YYYY` — every required record in that calendar year.
- `FULL_AVAILABLE_HISTORY` — all available records, including pagination,
  downloads, hidden rows, and relevant footnotes.

A result only applies to its stated scope.

## Repository map

```text
src/etf_disclosures/      deterministic validation and classification
                           plus provider-neutral collection planning
adapters/                 issuer-specific source and interpretation rules
schemas/                  portable JSON schemas
examples/                 synthetic evidence records
tests/                    behavioral tests for safety invariants
skill/                    source skills for evidence collection and calibration
plugins/                  installable ChatGPT/Codex plugin package
docs/                     product, workflow, and integration documentation
```

## Adding an issuer

1. Copy `adapters/template.json` and document the issuer's official source
   hierarchy, native metric, fields, scope requirements, and negative rule.
2. Keep the adapter in `draft` or `calibrating` while collecting approved cases.
3. Add one ordinary case and one edge case as regression fixtures.
4. Mark the adapter `verified` only after its interpretation has been reviewed.

Maturity is tracked per metric. An unverified metric can organize evidence but
cannot emit `YES` or `NO`, even when another metric for that issuer is verified.

## Boundaries

- Search results and third-party sites may help locate a source, but are not
  evidence.
- Distribution data and realized-gain data are not interchangeable.
- Absence from a list is not zero unless a verified issuer rule explicitly says
  so.
- The framework reports issuer-published information; it does not provide tax,
  legal, or investment advice.

## Current status

This is a v0.3 beta framework. The iShares and Vanguard adapters remain
`calibrating`, and BondBloxx remains `draft`; real issuer research should stay
`UNKNOWN` until approved cases justify marking an adapter `verified`.

The first documented forward test is [IVV for 2025](docs/forward-test-ivv.md).
It intentionally remains `REVIEW_REQUIRED` because not every official source
path was fully extracted.

The CLI can also extract the public data object from issuer-embedded Flourish
visualizations. The live parser was forward-tested against iShares' 2026
mid-year capital-gains visualization and recovered positive BDVL, BIDD, BILT,
and IALT rows without treating them as verified adapter outcomes.

The iShares fund-page collector has also been live-tested end to end against
IVV: official table extraction produced confirmed issuer-native evidence and a
positive finding, while the calibrating metric correctly kept the normalized
classification `UNKNOWN`.

The automatic IVV path is documented in
[the 2026-12-10 forward test](docs/forward-test-ivv-automatic.md). It resolves
the fund URL, reads the official fund table and calibrated Capital Gains Center
embeds, and completes the requested current coverage without treating absence
from a gains list as zero.

## License

MIT. See [LICENSE](LICENSE).

