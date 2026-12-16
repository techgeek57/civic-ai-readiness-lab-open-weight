"""Minimal localhost JSON API for the Civic AI Readiness Lab engine."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from readiness import evaluate_use_case

HOST = "127.0.0.1"
PORT = 8765
MAX_BODY_BYTES = 16 * 1024
JSON_CONTENT_TYPE = "application/json"
HTML_CONTENT_TYPE = "text/html; charset=utf-8"
INDEX_PATH = Path(__file__).resolve().with_name("index.html")


def _reject_nonstandard_json(_value: str) -> None:
    raise ValueError("Non-standard JSON constants are not allowed.")


class ReadinessHandler(BaseHTTPRequestHandler):
    """Serve the health check and screening endpoints over JSON."""

    protocol_version = "HTTP/1.0"
    default_request_version = "HTTP/1.0"
    server_version = "CivicReadinessAPI/1.0"
    sys_version = ""

    def version_string(self) -> str:
        return self.server_version

    def log_message(self, format: str, *args: object) -> None:
        return

    def log_error(self, format: str, *args: object) -> None:
        return

    def do_GET(self) -> None:
        path = self._request_path()
        if path == "/":
            self._send_index()
        elif path == "/health":
            self._send_json(200, {"status": "ok"})
        elif path == "/evaluate":
            self._send_error(405, "Method not allowed.", allow="POST")
        else:
            self._send_error(404, "Not found.")

    def do_POST(self) -> None:
        path = self._request_path()
        if path in ("/", "/health"):
            self._send_error(405, "Method not allowed.", allow="GET")
            return
        if path != "/evaluate":
            self._send_error(404, "Not found.")
            return

        if self.headers.get("Transfer-Encoding") is not None:
            self._send_error(
                400,
                "Transfer-Encoding is not supported; provide a valid Content-Length.",
            )
            return

        content_length = self._parse_content_length()
        if content_length is None:
            return

        if not self._has_json_content_type():
            self._send_error(415, "Content-Type must be application/json.")
            return

        try:
            body = self.rfile.read(content_length)
        except OSError:
            self._send_error(400, "Request body could not be read.")
            return
        if len(body) != content_length:
            self._send_error(400, "Request body did not match Content-Length.")
            return

        try:
            scenario = json.loads(
                body.decode("utf-8"),
                parse_constant=_reject_nonstandard_json,
            )
        except (UnicodeDecodeError, ValueError, RecursionError):
            self._send_error(400, "Request body must contain valid JSON.")
            return

        if not isinstance(scenario, dict):
            self._send_error(400, "Request body must be a JSON object.")
            return

        try:
            result = evaluate_use_case(scenario)
        except Exception:
            self._send_error(500, "Internal server error.")
            return

        self._send_json(200, result)

    def __getattr__(self, name: str):
        if name.startswith("do_"):
            return self._method_not_allowed
        raise AttributeError(name)

    def _method_not_allowed(self) -> None:
        path = self._request_path()
        if path in ("/", "/health"):
            self._send_error(405, "Method not allowed.", allow="GET")
        elif path == "/evaluate":
            self._send_error(405, "Method not allowed.", allow="POST")
        else:
            self._send_error(404, "Not found.")

    def _request_path(self) -> str:
        return self.path.partition("?")[0]

    def _parse_content_length(self) -> int | None:
        values = self.headers.get_all("Content-Length", [])
        if len(values) != 1:
            self._send_error(400, "A single valid Content-Length header is required.")
            return None

        raw_value = values[0].strip()
        if not raw_value.isascii() or not raw_value.isdigit():
            self._send_error(400, "Content-Length must be a positive integer.")
            return None

        normalized = raw_value.lstrip("0")
        if not normalized:
            self._send_error(400, "Content-Length must be a positive integer.")
            return None
        if len(normalized) > len(str(MAX_BODY_BYTES)):
            self._send_error(413, "Request body exceeds the 16 KiB limit.")
            return None

        content_length = int(normalized)
        if content_length > MAX_BODY_BYTES:
            self._send_error(413, "Request body exceeds the 16 KiB limit.")
            return None
        return content_length

    def _has_json_content_type(self) -> bool:
        values = self.headers.get_all("Content-Type", [])
        if len(values) != 1:
            return False
        media_type = values[0].split(";", 1)[0].strip().lower()
        return media_type == JSON_CONTENT_TYPE

    def send_error(self, code, message=None, explain=None) -> None:
        status = int(code)
        safe_messages = {
            400: "Bad request.",
            404: "Not found.",
            405: "Method not allowed.",
            413: "Request body exceeds the 16 KiB limit.",
            414: "Request URI too long.",
            415: "Content-Type must be application/json.",
            431: "Request headers too large.",
            501: "Not implemented.",
            505: "HTTP version not supported.",
        }
        self._send_json(
            status,
            {"error": safe_messages.get(status, "Request could not be processed.")},
            close=True,
        )

    def _send_error(
        self,
        status: int,
        message: str,
        *,
        allow: str | None = None,
    ) -> None:
        extra_headers = {"Allow": allow} if allow is not None else None
        self._send_json(
            status,
            {"error": message},
            extra_headers=extra_headers,
            close=True,
        )

    def _send_json(
        self,
        status: int,
        payload: dict[str, object],
        *,
        extra_headers: dict[str, str] | None = None,
        close: bool = False,
    ) -> None:
        try:
            body = json.dumps(
                payload,
                separators=(",", ":"),
                allow_nan=False,
            ).encode("utf-8")
        except (TypeError, ValueError, RecursionError):
            status = 500
            body = b'{"error":"Internal server error."}'
            extra_headers = None
            close = True

        self._send_body(
            status,
            body,
            JSON_CONTENT_TYPE,
            extra_headers=extra_headers,
            close=close,
        )

    def _send_index(self) -> None:
        try:
            body = INDEX_PATH.read_bytes()
        except OSError:
            self._send_error(500, "Internal server error.")
            return
        self._send_body(200, body, HTML_CONTENT_TYPE)

    def _send_body(
        self,
        status: int,
        body: bytes,
        content_type: str,
        *,
        extra_headers: dict[str, str] | None = None,
        close: bool = False,
    ) -> None:
        if close:
            self.close_connection = True
        if getattr(self, "request_version", None) == "HTTP/0.9":
            self.request_version = "HTTP/1.0"

        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if close:
            self.send_header("Connection", "close")
        if extra_headers:
            for name, value in extra_headers.items():
                self.send_header(name, value)
        self.end_headers()

        if getattr(self, "command", None) != "HEAD":
            self.wfile.write(body)


class LocalHTTPServer(ThreadingHTTPServer):
    """Threaded HTTP server restricted to the local loopback interface."""

    daemon_threads = True
    allow_reuse_address = True

    def __init__(
        self,
        server_address: tuple[str, int] = (HOST, PORT),
        RequestHandlerClass: type[BaseHTTPRequestHandler] = ReadinessHandler,
    ) -> None:
        if server_address[0] != HOST:
            raise ValueError(f"Refusing to bind to a non-local address; use {HOST}.")
        super().__init__(server_address, RequestHandlerClass)

    def handle_error(self, request, client_address) -> None:
        return


def create_server(port: int = PORT) -> LocalHTTPServer:
    """Create a localhost-only server instance without starting it."""
    return LocalHTTPServer((HOST, port), ReadinessHandler)


def main() -> None:
    server = create_server()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
