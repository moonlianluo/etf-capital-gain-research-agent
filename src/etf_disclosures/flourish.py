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


def load_source(source: str) -> str:
    if source.startswith(("https://", "http://")):
        request = Request(source, headers={"User-Agent": "etf-official-distribution-research/0.1"})
        with urlopen(request, timeout=30) as response:
            return response.read().decode("utf-8")
    return Path(source).read_text(encoding="utf-8")

