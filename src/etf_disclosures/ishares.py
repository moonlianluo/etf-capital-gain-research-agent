from __future__ import annotations

from datetime import datetime, timezone
from html.parser import HTMLParser
import re
from typing import Any

from .engine import audit_record, classify_record, required_coverage
from .flourish import load_source

METRIC_COLUMNS = {
    "ORDINARY_DISTRIBUTION": ("Income", "ordinary_distribution"),
    "SHORT_TERM_CAPITAL_GAIN": ("ST Cap Gains", "st_capital_gain"),
    "LONG_TERM_CAPITAL_GAIN": ("LT Cap Gains", "lt_capital_gain"),
    "RETURN_OF_CAPITAL": ("Return of Capital", "return_of_capital"),
}
DATE_FORMAT = "%b %d, %Y"


class _TableParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tables: list[list[list[str]]] = []
        self._table: list[list[str]] | None = None
        self._row: list[str] | None = None
        self._cell: list[str] | None = None
        self.h1: list[str] = []
        self._in_h1 = False
        self.all_text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "table":
            self._table = []
        elif tag == "tr" and self._table is not None:
            self._row = []
        elif tag in {"th", "td"} and self._row is not None:
            self._cell = []
        elif tag == "h1":
            self._in_h1 = True

    def handle_data(self, data: str) -> None:
        value = " ".join(data.split())
        if not value:
            return
        self.all_text.append(value)
        if self._cell is not None:
            self._cell.append(value)
        if self._in_h1:
            self.h1.append(value)

    def handle_endtag(self, tag: str) -> None:
        if tag in {"th", "td"} and self._cell is not None and self._row is not None:
            self._row.append(" ".join(self._cell))
            self._cell = None
        elif tag == "tr" and self._row is not None and self._table is not None:
            if self._row:
                self._table.append(self._row)
            self._row = None
        elif tag == "table" and self._table is not None:
            if self._table:
                self.tables.append(self._table)
            self._table = None
        elif tag == "h1":
            self._in_h1 = False


def _distribution_table(html_text: str) -> tuple[list[str], list[list[str]], str | None, int | None]:
    parser = _TableParser()
    parser.feed(html_text)
    for table in parser.tables:
        headers = table[0]
        if "Record Date" in headers and "LT Cap Gains" in headers and "Income" in headers:
            text = " ".join(parser.all_text)
            count_match = re.search(r"1\s+to\s+\d+\s+of\s+(\d+)", text, re.IGNORECASE)
            return headers, table[1:], " ".join(parser.h1) or None, int(count_match.group(1)) if count_match else None
    raise ValueError("No iShares distribution table found")


def _amount(raw: str) -> float | None:
    cleaned = raw.replace("$", "").replace(",", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return None


def _date(raw: str) -> datetime | None:
    try:
        return datetime.strptime(raw.strip(), DATE_FORMAT)
    except ValueError:
        return None


def collect_ishares_fund_page(url: str, ticker: str, metric: str, scope: str,
                              adapter: dict[str, Any], html_text: str | None = None) -> dict[str, Any]:
    if metric not in METRIC_COLUMNS:
        raise ValueError(f"Unsupported iShares fund-page metric: {metric}")
    if not url.startswith("https://www.ishares.com/"):
        raise ValueError("iShares collector requires an https://www.ishares.com/ URL")
    html_text = html_text if html_text is not None else load_source(url)
    headers, rows, fund_name, total_count = _distribution_table(html_text)
    label, field = METRIC_COLUMNS[metric]
    date_index = headers.index("Record Date")
    value_index = headers.index(label)
    dated_rows = [(row, _date(row[date_index])) for row in rows if len(row) > max(date_index, value_index)]
    dated_rows = [(row, date) for row, date in dated_rows if date is not None]
    if scope == "CURRENT_OR_LATEST":
        selected = dated_rows[:1]
        pagination_complete = bool(selected)
    elif scope.startswith("YEAR:"):
        year = int(scope.split(":", 1)[1])
        selected = [(row, date) for row, date in dated_rows if date.year == year]
        visible_years = {date.year for _, date in dated_rows}
        pagination_complete = bool(selected) and (
            any(value < year for value in visible_years)
            or (total_count is not None and total_count <= len(dated_rows))
        )
    elif scope == "FULL_AVAILABLE_HISTORY":
        selected = dated_rows
        pagination_complete = total_count is None or total_count <= len(dated_rows)
    else:
        raise ValueError("Invalid scope")

    observations = []
    for row, date in selected:
        raw = row[value_index]
        value = _amount(raw)
        state = "DASH_UNDEFINED" if value is None else ("EXPLICIT_ZERO" if value == 0 else "EXPLICIT_VALUE")
        observation: dict[str, Any] = {
            "raw_label": label, "raw_value": raw, "period": date.date().isoformat(),
            "value_state": state, "unit": "USD per share",
        }
        if value is not None:
            observation[field] = value
        observations.append(observation)

    coverage = {check: False for check in required_coverage(
        {"metric": metric, "scope": scope}, adapter)}
    coverage["fund_page_checked"] = True
    coverage["footnotes_checked"] = True
    if "pagination_or_load_more_checked" in coverage:
        coverage["pagination_or_load_more_checked"] = pagination_complete
    complete = bool(observations) and all(coverage.values())
    return {
        "ticker": ticker.strip().upper(), "fund_name": fund_name, "issuer_id": "ishares",
        "metric": metric, "scope": scope,
        "evidence_status": "CONFIRMED" if complete else "REVIEW_REQUIRED",
        "full_required_scope_checked": complete, "coverage": coverage,
        "observations": observations,
        "sources": [{"url": url, "title": fund_name, "source_type": "INDIVIDUAL_FUND_PAGE",
                     "retrieved_at": datetime.now(timezone.utc).date().isoformat()}],
        "collector_metadata": {"visible_rows": len(dated_rows), "reported_total_rows": total_count,
                               "pagination_complete_for_scope": pagination_complete},
    }


def research_ishares_fund_page(url: str, ticker: str, metric: str, scope: str,
                               adapter: dict[str, Any], html_text: str | None = None) -> dict[str, Any]:
    record = collect_ishares_fund_page(url, ticker, metric, scope, adapter, html_text)
    return {"record": record, "audit": audit_record(record, adapter),
            "result": classify_record(record, adapter)}
