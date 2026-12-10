from __future__ import annotations

import argparse
import json
from pathlib import Path

from .api import serve
from .collector import collect_flourish_rows, create_research_plan
from .engine import audit_record, classify_record, load_adapter, validate_record
from .flourish import extract_flourish_data, load_source, normalize_capital_gain_rows
from .ishares import research_ishares_fund_page
from .ishares_research import load_fund_registry, research_ishares_ticker


def _read_json(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and classify ETF official-distribution evidence")
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command in ("validate", "classify", "audit"):
        child = subparsers.add_parser(command)
        child.add_argument("record")
        child.add_argument("--adapter", help="Override adapter JSON path")
    extract_parser = subparsers.add_parser("extract-flourish")
    extract_parser.add_argument("source", help="Flourish embed URL or downloaded HTML file")
    normalize_parser = subparsers.add_parser("normalize-flourish")
    normalize_parser.add_argument("source", help="Flourish embed URL or downloaded HTML file")
    research_parser = subparsers.add_parser("research", help="Audit and classify an existing evidence record")
    research_parser.add_argument("record")
    research_parser.add_argument("--adapter", help="Override adapter JSON path")
    plan_parser = subparsers.add_parser("plan", help="Create a browser-agent collection plan")
    plan_parser.add_argument("ticker")
    plan_parser.add_argument("--issuer", required=True)
    plan_parser.add_argument("--metric", required=True)
    plan_parser.add_argument("--scope", default="CURRENT_OR_LATEST")
    plan_parser.add_argument("--adapter", help="Override adapter JSON path")
    collect_parser = subparsers.add_parser("collect-flourish", help="Collect normalized rows from a public Flourish embed")
    collect_parser.add_argument("source")
    collect_parser.add_argument("--ticker")
    serve_parser = subparsers.add_parser("serve", help="Run the local JSON API worker")
    serve_parser.add_argument("--host", default="127.0.0.1")
    serve_parser.add_argument("--port", type=int, default=8787)
    ishares_parser = subparsers.add_parser("research-ishares", help="Run the iShares fund-page collector end to end")
    ishares_parser.add_argument("url")
    ishares_parser.add_argument("--ticker", required=True)
    ishares_parser.add_argument("--metric", required=True)
    ishares_parser.add_argument("--scope", default="CURRENT_OR_LATEST")
    run_parser = subparsers.add_parser("run", help="Resolve a supported ticker and run issuer research")
    run_parser.add_argument("ticker")
    run_parser.add_argument("--issuer", default="ishares")
    run_parser.add_argument("--metric", required=True)
    run_parser.add_argument("--scope", default="CURRENT_OR_LATEST")
    args = parser.parse_args()

    if args.command == "extract-flourish":
        print(json.dumps(extract_flourish_data(load_source(args.source)), indent=2, ensure_ascii=False))
        return 0
    if args.command == "normalize-flourish":
        extracted = extract_flourish_data(load_source(args.source))
        print(json.dumps(normalize_capital_gain_rows(extracted), indent=2, ensure_ascii=False))
        return 0
    if args.command == "collect-flourish":
        print(json.dumps(collect_flourish_rows(args.source, args.ticker), indent=2, ensure_ascii=False))
        return 0
    if args.command == "serve":
        serve(args.host, args.port)
        return 0
    if args.command == "research-ishares":
        project_root = Path(__file__).resolve().parents[2]
        adapter = load_adapter(project_root / "adapters" / "ishares.json")
        print(json.dumps(research_ishares_fund_page(args.url, args.ticker, args.metric, args.scope, adapter),
                         indent=2, ensure_ascii=False))
        return 0
    if args.command == "run":
        if args.issuer != "ishares":
            parser.error("Automated ticker research currently supports only --issuer ishares")
        project_root = Path(__file__).resolve().parents[2]
        adapter = load_adapter(project_root / "adapters" / "ishares.json")
        registry = load_fund_registry(project_root / "adapters" / "ishares-funds.json")
        print(json.dumps(research_ishares_ticker(args.ticker, args.metric, args.scope, adapter, registry),
                         indent=2, ensure_ascii=False))
        return 0

    project_root = Path(__file__).resolve().parents[2]
    if args.command == "plan":
        adapter_path = Path(args.adapter) if args.adapter else project_root / "adapters" / f"{args.issuer}.json"
        adapter = load_adapter(adapter_path)
        try:
            output = create_research_plan(args.ticker, args.issuer, args.metric, args.scope, adapter)
        except ValueError as error:
            parser.error(str(error))
        print(json.dumps(output, indent=2, ensure_ascii=False))
        return 0

    record = _read_json(args.record)
    adapter_path = Path(args.adapter) if args.adapter else project_root / "adapters" / f"{record['issuer_id']}.json"
    adapter = load_adapter(adapter_path)

    if args.command == "validate":
        errors = validate_record(record, adapter)
        if errors:
            print("INVALID")
            for error in errors:
                print(f"- {error}")
            return 1
        print("VALID")
        return 0

    if args.command == "research":
        output = {"audit": audit_record(record, adapter), "result": classify_record(record, adapter)}
    else:
        output = audit_record(record, adapter) if args.command == "audit" else classify_record(record, adapter)
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

