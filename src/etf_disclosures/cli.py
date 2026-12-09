from __future__ import annotations

import argparse
import json
from pathlib import Path

from .engine import audit_record, classify_record, load_adapter, validate_record
from .flourish import extract_flourish_data, load_source, normalize_capital_gain_rows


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
    args = parser.parse_args()

    if args.command == "extract-flourish":
        print(json.dumps(extract_flourish_data(load_source(args.source)), indent=2, ensure_ascii=False))
        return 0
    if args.command == "normalize-flourish":
        extracted = extract_flourish_data(load_source(args.source))
        print(json.dumps(normalize_capital_gain_rows(extracted), indent=2, ensure_ascii=False))
        return 0

    record = _read_json(args.record)
    project_root = Path(__file__).resolve().parents[2]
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

