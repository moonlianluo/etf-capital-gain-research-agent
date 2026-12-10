# Local API worker

Start the synchronous JSON worker:

```powershell
etf-research serve
```

It listens on `127.0.0.1:8787` by default and has no authentication. Keep it
local. Binding to another interface is an explicit deployment decision and
requires authentication, TLS, request throttling, and production supervision.

## Endpoints

### `GET /health`

Returns service health.

### `POST /v1/plans`

```json
{"ticker":"IVV","issuer_id":"ishares","metric":"LONG_TERM_CAPITAL_GAIN","scope":"YEAR:2025"}
```

Returns a provider-neutral collection plan.

### `POST /v1/collect/flourish`

```json
{"issuer_id":"ishares","source":"https://flo.uri.sh/visualisation/30160034/embed","ticker":"BDVL"}
```

The URL must use HTTP(S) and match the issuer adapter's domain allowlist. The
result remains `REVIEW_REQUIRED` until column meanings and footnotes are mapped
into an evidence record.

### `POST /v1/research`

Send `{"record": <evidence-record>}`. The response contains `audit` and
`result` from the same deterministic engine as the CLI.

Requests are limited to 1 MB. Invalid client input returns `400`, oversized
input returns `413`, and an unreachable upstream collector returns `502`.

### `POST /v1/research/ishares`

```json
{"url":"https://www.ishares.com/us/products/239726/ivv","ticker":"IVV","metric":"ORDINARY_DISTRIBUTION","scope":"CURRENT_OR_LATEST"}
```

Runs official-page collection, coverage audit, and classification in one call.
Only `https://www.ishares.com/` fund URLs are accepted.

### `POST /v1/run`

```json
{"ticker":"IVV","issuer_id":"ishares","metric":"LONG_TERM_CAPITAL_GAIN","scope":"CURRENT_OR_LATEST"}
```

Resolves a supported ticker and runs fund-page plus Capital Gains Center
collection. The supported registry currently contains IVV and BDVL. Unknown
tickers fail explicitly instead of being guessed.
