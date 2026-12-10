# User guide

## Use with an AI

Install or provide `skill/research-etf-official-distributions` to an AI that can
browse websites and inspect downloaded files. Ask with tickers, metric, and
scope:

```text
Use $research-etf-official-distributions to research short- and long-term
capital-gain distributions for IVV and VOO for YEAR:2025. Use only issuer-owned
sources and report incomplete coverage.
```

The skill guides investigation. The Python engine validates the evidence record
and prevents an unsupported definitive classification.

For a model-independent handoff, generate a collection plan:

```powershell
etf-research plan IVV --issuer ishares `
  --metric LONG_TERM_CAPITAL_GAIN --scope YEAR:2025 > plan.json
```

Give `plan.json` to any browser-capable AI and require its output to follow
`schemas/evidence-record.schema.json`. The plan contains the adapter knowledge;
no provider-specific prompt library is required.

## Use as a Python package or CLI

Prepare an evidence JSON record, then run:

```powershell
etf-research validate evidence.json
etf-research audit evidence.json
etf-research classify evidence.json
etf-research research evidence.json
```

`research` returns the audit and result together. It operates on an already
collected evidence record; it does not pretend to automate browser collection.
`normalize-flourish` separates `fund_name`, `ticker`, and `fund_url` while
preserving `raw_html` and all raw columns.

To collect a ticker row directly from a public issuer embed:

```powershell
etf-research collect-flourish <embed-url> --ticker BDVL
```

This produces a collection artifact, not a confirmed conclusion. Review its
column meanings and footnotes, then map it into an evidence record.

For a supported iShares fund page, run collection, audit, and classification
in one command:

```powershell
etf-research research-ishares <official-fund-url> --ticker IVV `
  --metric ORDINARY_DISTRIBUTION --scope CURRENT_OR_LATEST
```

The output deliberately separates confirmed observations from metric maturity.
A calibrating metric can produce a `POSITIVE` finding while its normalized
classification remains `UNKNOWN`.

For a supported ticker, omit the URL entirely:

```powershell
etf-research run IVV --metric LONG_TERM_CAPITAL_GAIN `
  --scope CURRENT_OR_LATEST
```

This resolves the fund from `adapters/ishares-funds.json`, collects the fund
table, checks calibrated official Capital Gains Center embeds, and merges the
coverage. Use adapter calibration to add a ticker; the resolver never guesses.

## Use as a local API worker

```powershell
etf-research serve
```

Applications can call `POST /v1/plans`, `POST /v1/collect/flourish`, and
`POST /v1/research`. The default listener is localhost-only and unauthenticated.
See [the API guide](api.md) for request bodies and deployment boundaries.

This mode is useful when another agent, browser automation system, or human
researcher performs collection.

Each observation must state whether its value is `EXPLICIT_VALUE`,
`EXPLICIT_ZERO`, `NOT_APPLICABLE`, `NOT_REPORTED`, `MISSING`, or
`DASH_UNDEFINED`. Do not store a dash or blank as numeric zero.

## Future durable-job API

For long-running and batch collection, a later service can add:

- `POST /research-jobs` — accept tickers, metric, and scope;
- `GET /research-jobs/{id}` — show progress and blocked sources;
- `GET /research-jobs/{id}/results` — return structured results;
- `GET /research-jobs/{id}/evidence` — download the evidence package;
- `POST /reviews` — approve or correct an interpretation.

The service layer should call the same validation, audit, and classification
functions rather than implementing separate business rules.

## Choosing a scope

- Use `CURRENT_OR_LATEST` for the most recent issuer-published period.
- Use `YEAR:YYYY` for a calendar-year question.
- Use `FULL_AVAILABLE_HISTORY` only when all accessible pages, downloads,
  hidden rows, and relevant ticker history are checked.

