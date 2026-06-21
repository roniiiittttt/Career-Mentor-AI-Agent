"""Dependency-light local preview server.

This serves the complete frontend *and* the deterministic analysis API. It only
requires Pydantic, making it useful for demos before the optional ADK stack is
installed. Production runs through ``career_pilot.main`` and FastAPI.
"""

from __future__ import annotations

import argparse
import json
from functools import partial
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from pydantic import ValidationError

from career_pilot import __version__
from career_pilot.core.demo_engine import build_demo_report
from career_pilot.core.schemas import CareerRequest

STATIC_DIR = Path(__file__).parent / "static"


class CareerPilotPreviewHandler(SimpleHTTPRequestHandler):
    def end_headers(self) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        super().end_headers()

    def do_GET(self) -> None:  # noqa: N802 - stdlib handler contract
        if self.path == "/api/health":
            self._json_response(
                HTTPStatus.OK,
                {"status": "healthy", "version": __version__, "mode": "local-preview"},
            )
            return
        if self.path == "/":
            self.path = "/index.html"
        super().do_GET()

    def do_POST(self) -> None:  # noqa: N802 - stdlib handler contract
        if self.path != "/api/analyze":
            self._json_response(HTTPStatus.NOT_FOUND, {"detail": "Not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 20_000:
                raise ValueError("Request body must be between 1 and 20,000 bytes")
            payload = CareerRequest.model_validate_json(self.rfile.read(length))
            report = build_demo_report(payload)
            self._json_response(HTTPStatus.OK, report.model_dump(mode="json"))
        except (ValidationError, ValueError, json.JSONDecodeError) as error:
            self._json_response(HTTPStatus.BAD_REQUEST, {"detail": str(error)})

    def _json_response(self, status: HTTPStatus, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        # Never log request bodies; keep the local preview terminal quiet.
        print(f"[CareerPilot] {self.address_string()} — {format % args}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the CareerPilot local preview")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    handler = partial(CareerPilotPreviewHandler, directory=str(STATIC_DIR))
    server = ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    print(f"CareerPilot is ready at http://127.0.0.1:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nCareerPilot preview stopped.")


if __name__ == "__main__":
    main()

