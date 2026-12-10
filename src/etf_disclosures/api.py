from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlparse
from urllib.error import URLError

from .collector import collect_flourish_rows, create_research_plan
from .engine import audit_record, classify_record, load_adapter
from .ishares import research_ishares_fund_page
from .ishares_research import load_fund_registry, research_ishares_ticker

MAX_BODY_BYTES = 1_000_000


def _adapter(project_root: Path, issuer_id: str) -> dict[str, Any]:
    if not issuer_id or not issuer_id.replace("-", "").isalnum():
        raise ValueError("issuer_id must contain only letters, digits, or hyphens")
    path = project_root / "adapters" / f"{issuer_id}.json"
    if not path.is_file():
        raise ValueError(f"Unknown issuer adapter: {issuer_id}")
    return load_adapter(path)


def _allowed_web_source(source: str, adapter: dict[str, Any]) -> bool:
    parsed = urlparse(source)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        return False
    host = parsed.hostname.lower()
    return any(host == domain.lower() or host.endswith("." + domain.lower())
               for domain in adapter.get("allowed_domains", []))


def dispatch(method: str, path: str, body: dict[str, Any] | None, project_root: Path,
             flourish_collector: Callable[[str, str | None], dict[str, Any]] = collect_flourish_rows
             ) -> tuple[int, dict[str, Any]]:
    """Dispatch one API request. Kept separate from HTTP for deterministic tests."""
    if method == "GET" and path == "/health":
        return 200, {"status": "ok", "service": "etf-distribution-research-worker"}
    if method != "POST":
        return 404, {"error": "not_found"}
    if not isinstance(body, dict):
        return 400, {"error": "invalid_json_object"}

    try:
        if path == "/v1/plans":
            issuer_id = str(body.get("issuer_id", ""))
            adapter = _adapter(project_root, issuer_id)
            plan = create_research_plan(str(body.get("ticker", "")), issuer_id,
                                        str(body.get("metric", "")),
                                        str(body.get("scope", "CURRENT_OR_LATEST")), adapter)
            return 200, plan
        if path == "/v1/research":
            record = body.get("record")
            if not isinstance(record, dict):
                raise ValueError("record must be an object")
            adapter = _adapter(project_root, str(record.get("issuer_id", "")))
            return 200, {"audit": audit_record(record, adapter),
                         "result": classify_record(record, adapter)}
        if path == "/v1/collect/flourish":
            issuer_id = str(body.get("issuer_id", ""))
            adapter = _adapter(project_root, issuer_id)
            source = str(body.get("source", ""))
            if not _allowed_web_source(source, adapter):
                raise ValueError("source must be an HTTP(S) URL on the issuer adapter allowlist")
            ticker = body.get("ticker")
            return 200, flourish_collector(source, str(ticker) if ticker is not None else None)
        if path == "/v1/research/ishares":
            adapter = _adapter(project_root, "ishares")
            return 200, research_ishares_fund_page(
                str(body.get("url", "")), str(body.get("ticker", "")),
                str(body.get("metric", "")), str(body.get("scope", "CURRENT_OR_LATEST")), adapter)
        if path == "/v1/run":
            issuer_id = str(body.get("issuer_id", "ishares"))
            if issuer_id != "ishares":
                raise ValueError("Automated ticker research currently supports only issuer_id=ishares")
            adapter = _adapter(project_root, issuer_id)
            registry = load_fund_registry(project_root / "adapters" / "ishares-funds.json")
            return 200, research_ishares_ticker(str(body.get("ticker", "")),
                                                str(body.get("metric", "")),
                                                str(body.get("scope", "CURRENT_OR_LATEST")),
                                                adapter, registry)
    except URLError as error:
        return 502, {"error": "upstream_unavailable", "detail": str(error.reason)}
    except (KeyError, TypeError, ValueError) as error:
        return 400, {"error": "invalid_request", "detail": str(error)}
    return 404, {"error": "not_found"}


def handler_factory(project_root: Path) -> type[BaseHTTPRequestHandler]:
    class ApiHandler(BaseHTTPRequestHandler):
        def _send(self, status: int, payload: dict[str, Any]) -> None:
            encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def do_GET(self) -> None:  # noqa: N802
            status, payload = dispatch("GET", self.path, None, project_root)
            self._send(status, payload)

        def do_POST(self) -> None:  # noqa: N802
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self._send(400, {"error": "invalid_content_length"})
                return
            if length <= 0 or length > MAX_BODY_BYTES:
                self._send(413 if length > MAX_BODY_BYTES else 400, {"error": "invalid_body_size"})
                return
            try:
                body = json.loads(self.rfile.read(length))
            except (UnicodeDecodeError, json.JSONDecodeError):
                self._send(400, {"error": "invalid_json"})
                return
            status, payload = dispatch("POST", self.path, body, project_root)
            self._send(status, payload)

        def log_message(self, format: str, *args: Any) -> None:
            return

    return ApiHandler


def serve(host: str = "127.0.0.1", port: int = 8787, project_root: Path | None = None) -> None:
    root = project_root or Path(__file__).resolve().parents[2]
    server = ThreadingHTTPServer((host, port), handler_factory(root))
    print(f"ETF research worker listening on http://{host}:{server.server_port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
