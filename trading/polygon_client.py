"""Very small Polygon client used by the stock agent.

This module keeps the integration intentionally tiny:
- authentication via `POLYGON_API_KEY`
- JSON requests through the standard library
- only the endpoints needed for the lightweight stock update
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from os import getenv
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import json


BASE_URL = "https://api.polygon.io"
PROJECT_ROOT = Path(__file__).resolve().parent.parent


class PolygonError(RuntimeError):
    """Raised when Polygon returns an error or the request cannot be made."""


@dataclass(frozen=True)
class PolygonClient:
    api_key: str

    @classmethod
    def from_env(cls) -> "PolygonClient":
        api_key = getenv("POLYGON_API_KEY", "").strip() or load_key_from_dotenv()
        if not api_key:
            raise PolygonError(
                "POLYGON_API_KEY is missing. Set it in your environment before running the agent."
            )
        return cls(api_key=api_key)

    def get_json(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        query = dict(params or {})
        query["apiKey"] = self.api_key
        url = f"{BASE_URL}{path}?{urlencode(query)}"
        request = Request(url, headers={"Accept": "application/json"})

        try:
            with urlopen(request, timeout=20) as response:
                payload = response.read().decode("utf-8")
        except HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace") if exc.fp else ""
            raise PolygonError(f"Polygon request failed: {exc.code} {exc.reason} {body}".strip()) from exc
        except URLError as exc:
            raise PolygonError(f"Polygon request failed: {exc.reason}") from exc

        try:
            data = json.loads(payload)
        except json.JSONDecodeError as exc:
            raise PolygonError("Polygon returned invalid JSON.") from exc

        status = data.get("status")
        if status and status != "OK":
            message = data.get("error") or data.get("message") or "unknown error"
            raise PolygonError(f"Polygon returned status={status}: {message}")
        return data

    def get_ticker_overview(self, ticker: str) -> dict[str, Any]:
        return self.get_json(f"/v3/reference/tickers/{ticker}")

    def get_previous_day_bar(self, ticker: str) -> dict[str, Any]:
        return self.get_json(f"/v2/aggs/ticker/{ticker}/prev")


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_key_from_dotenv() -> str:
    dotenv_path = PROJECT_ROOT / ".env"
    if not dotenv_path.exists():
        return ""

    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key.strip() == "POLYGON_API_KEY":
            return value.strip().strip('"').strip("'")
    return ""
