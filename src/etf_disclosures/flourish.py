from __future__ import annotations

from datetime import datetime, timezone
from html import unescape
import json
from pathlib import Path
import re
from typing import Any
from urllib.request import Request, urlopen


DATA_PATTERN = re.compile(r"_Flourish_data\s*=\s*(\{.*?\});", re.DOTALL)
TITLE_PATTERN = re.compile(r"<title>(.*?)</title>", re.DOTALL | re.IGNORECASE)
DATE_PATTERN = re.compile(r"new Date\((\d+)\)")
HREF_PATTERN = re.compile(r'href=["\']([^"\']+)["\']', re.IGNORECASE)
BOLD_PATTERN = re.compile(r"<b[^>]*>(.*?)</b>", re.IGNORECASE | re.DOTALL)
TAG_PATTERN = re.compile(r"<[^>]+>")


def _date_literal(match: re.Match[str]) -> str:
    milliseconds = int(match.group(1))
    value = datetime.fromtimestamp(milliseconds / 1000, tz=timezone.utc).date().isoformat()
    return json.dumps(value)


def extract_flourish_data(html_text: str) -> dict[str, Any]:
    """Extract the public data object embedded in a Flourish visualization."""
    data_match = DATA_PATTERN.search(html_text)
    if not data_match:
        raise ValueError("No _Flourish_data object found")

    json_text = DATE_PATTERN.sub(_date_literal, data_match.group(1))
    data, _ = json.JSONDecoder().raw_decode(json_text)
    for row in data.get("rows", []):
        row["columns"] = [unescape(value) if isinstance(value, str) else value for value in row.get("columns", [])]

    title_match = TITLE_PATTERN.search(html_text)
    return {
        "title": unescape(title_match.group(1).strip()) if title_match else None,
        "data": data,
    }


def load_source(source: str, timeout: int = 15) -> str:
    if source.startswith(("https://", "http://")):
        request = Request(source, headers={"User-Agent": "etf-official-distribution-research/0.1"})
        with urlopen(request, timeout=timeout) as response:
            return response.read().decode("utf-8")
    return Path(source).read_text(encoding="utf-8")


def parse_fund_cell(raw_html: str) -> dict[str, str | None]:
    """Split an issuer's linked fund cell without discarding the original HTML."""
    href = HREF_PATTERN.search(raw_html)
    bold = BOLD_PATTERN.search(raw_html)
    plain = " ".join(unescape(TAG_PATTERN.sub("", raw_html)).split())
    ticker = " ".join(TAG_PATTERN.sub("", bold.group(1)).split()) if bold else None
    fund_name = plain
    if ticker:
        suffix = re.compile(rf"\s*\(\s*{re.escape(ticker)}\s*\)\s*$", re.IGNORECASE)
        fund_name = suffix.sub("", plain).strip()
    return {"fund_name": fund_name or None, "ticker": ticker, "fund_url": href.group(1) if href else None,
            "raw_html": raw_html}


def normalize_capital_gain_rows(extracted: dict[str, Any]) -> dict[str, Any]:
    """Normalize common issuer Flourish capital-gain rows while preserving raw columns."""
    normalized = []
    for row in extracted.get("data", {}).get("rows", []):
        columns = row.get("columns", [])
        fund = parse_fund_cell(str(columns[0])) if columns else parse_fund_cell("")
        normalized.append({**fund, "columns": columns[1:], "raw_columns": columns})
    return {"title": extracted.get("title"), "rows": normalized}

