"""Standalone HTTP bridge connecting the React frontend to PipelineRunner.

This module does not alter any backend pipeline logic: it simply exposes HTTP
endpoints that invoke ``orchestrator.pipeline_runner.PipelineRunner`` as-is.
"""

from __future__ import annotations

from email import policy
from email.parser import BytesParser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import threading
from typing import Any

from orchestrator.pipeline_runner import PipelineRunner

HOST = os.environ.get("API_HOST", "127.0.0.1")
PORT = int(os.environ.get("API_PORT", "8000"))

_PIPELINE_LOCK = threading.Lock()


def _parse_uploaded_file(content_type: str, body: bytes) -> tuple[str, bytes]:
    """Extract the uploaded ``file`` part (filename, bytes) from multipart data."""
    if "multipart/form-data" not in content_type.lower():
        raise ValueError("Expected multipart/form-data request body.")

    raw_message = (
        f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode("utf-8")
        + body
    )
    message = BytesParser(policy=policy.default).parsebytes(raw_message)

    if not message.is_multipart():
        raise ValueError("Invalid multipart/form-data payload.")

    for part in message.iter_parts():
        field_name = part.get_param("name", header="content-disposition")
        if field_name == "file":
            filename = part.get_filename() or ""
            payload = part.get_payload(decode=True)
            if payload is None:
                payload = b""
            return filename, payload

    raise ValueError("Missing 'file' field in multipart upload.")


def _run_existing_pipeline(filename: str, file_bytes: bytes) -> dict[str, Any]:
    """Run the unmodified PipelineRunner on the uploaded Python source."""
    if not filename.lower().endswith(".py"):
        raise ValueError("Only Python (.py) files are supported.")

    try:
        uploaded_source = file_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Uploaded file must be valid UTF-8 text.") from exc

    with _PIPELINE_LOCK:
        runner = PipelineRunner(max_iterations=3)
        source_path: Path = runner.source_file
        original_bytes = source_path.read_bytes() if source_path.exists() else None
        needs_restore = original_bytes is not None and file_bytes != original_bytes

        try:
            if needs_restore:
                source_path.write_text(uploaded_source, encoding="utf-8")
                runner.source_code = uploaded_source

            context = runner.run()
            report = context.get("final_report")
            if not isinstance(report, dict):
                raise RuntimeError("Pipeline completed without generating a final report.")
            return report
        finally:
            if needs_restore and original_bytes is not None:
                source_path.write_bytes(original_bytes)


class PipelineRequestHandler(BaseHTTPRequestHandler):
    """HTTP handler bridging frontend requests to PipelineRunner."""

    server_version = "AITestGeneratorBridge/1.0"

    def _send_cors_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self._send_cors_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(HTTPStatus.NO_CONTENT)
        self._send_cors_headers()
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        if self.path.rstrip("/") == "/api/health":
            self._send_json(
                HTTPStatus.OK,
                {
                    "status": "ok",
                    "busy": _PIPELINE_LOCK.locked(),
                },
            )
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"detail": "Endpoint not found."})

    def do_POST(self) -> None:  # noqa: N802
        if self.path.rstrip("/") != "/api/pipeline/run":
            self._send_json(HTTPStatus.NOT_FOUND, {"detail": "Endpoint not found."})
            return

        content_length = int(self.headers.get("Content-Length", "0") or 0)
        if content_length <= 0:
            self._send_json(HTTPStatus.BAD_REQUEST, {"detail": "Empty request body."})
            return

        body = self.rfile.read(content_length)
        content_type = self.headers.get("Content-Type", "")

        try:
            filename, file_bytes = _parse_uploaded_file(content_type, body)
            report = _run_existing_pipeline(filename, file_bytes)
        except ValueError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"detail": str(exc)})
            return
        except Exception as exc:  # pragma: no cover - runtime bridge error path
            self._send_json(
                HTTPStatus.INTERNAL_SERVER_ERROR,
                {"detail": f"Pipeline execution failed: {exc}"},
            )
            return

        self._send_json(HTTPStatus.OK, report)


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), PipelineRequestHandler)
    server.daemon_threads = True
    print(f"AI Test Generator HTTP bridge listening on http://{HOST}:{PORT}")
    print("Connected to orchestrator.pipeline_runner.PipelineRunner (unmodified).")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down HTTP bridge...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
