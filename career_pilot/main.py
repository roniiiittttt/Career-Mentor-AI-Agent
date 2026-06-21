from __future__ import annotations

import os
import time
from collections import defaultdict, deque
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from career_pilot import __version__
from career_pilot.core.schemas import CareerReport, CareerRequest
from career_pilot.core.service import analyze_career

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(
    title="CareerPilot AI",
    version=__version__,
    description="Privacy-first multi-agent career navigation built with Google ADK.",
    docs_url="/api/docs",
    redoc_url=None,
)


class SlidingWindowLimiter:
    """Small in-process guard for the public demo; use Redis at multi-instance scale."""

    def __init__(self, requests: int = 20, window_seconds: int = 60) -> None:
        self.requests = requests
        self.window_seconds = window_seconds
        self.hits: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        bucket = self.hits[key]
        while bucket and bucket[0] < now - self.window_seconds:
            bucket.popleft()
        if len(bucket) >= self.requests:
            return False
        bucket.append(now)
        return True


limiter = SlidingWindowLimiter()


@app.middleware("http")
async def secure_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self' 'unsafe-inline'; "
        "script-src 'self'; img-src 'self' data:; connect-src 'self'"
    )
    return response


@app.get("/api/health")
async def health() -> dict:
    return {
        "status": "healthy",
        "version": __version__,
        "live_mode_available": bool(os.getenv("GOOGLE_API_KEY")),
    }


@app.post("/api/analyze", response_model=CareerReport)
async def analyze(
    payload: CareerRequest,
    request: Request,
    x_career_session: str | None = Header(default=None),
) -> CareerReport:
    client = request.client.host if request.client else "local"
    if not limiter.allow(client):
        raise HTTPException(status_code=429, detail="Too many analyses. Please retry in a minute.")
    return await analyze_career(payload, x_career_session)


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/{path:path}", include_in_schema=False)
async def frontend(path: str) -> FileResponse:
    candidate = STATIC_DIR / path
    if path and candidate.is_file() and STATIC_DIR in candidate.resolve().parents:
        return FileResponse(candidate)
    return FileResponse(STATIC_DIR / "index.html")

