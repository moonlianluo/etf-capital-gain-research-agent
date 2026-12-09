# Contributing

Issuer adapters are research rules, not ordinary configuration. A contribution
that changes source priority, field interpretation, or a negative condition
should include first-party evidence and behavioral cases.

## Development

```powershell
python -m pip install -e ".[dev]"
python -m pytest -q
```

## Adapter changes

1. Document the exact issuer-owned URL and navigation path.
2. Preserve raw labels, values, units, periods, and relevant footnotes.
3. Include an ordinary case and an edge case.
4. Test incomplete, missing, and inaccessible evidence.
5. Do not mark an adapter `verified` without reviewed cases.

Do not submit private client data, licensed datasets, credentials, copied
issuer documents, or evidence whose redistribution terms are unclear. Link to
official sources and use synthetic fixtures in the repository.

