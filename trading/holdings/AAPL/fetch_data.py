"""Polygon-powered stock snapshot update.

最小版本使用 Polygon 免费档可用的接口：
- ticker overview
- previous day bar
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from trading.polygon_client import PolygonClient, PolygonError, utc_now_iso


def trading_day_from_epoch_ms(value: int | float | None) -> str | None:
    if value is None:
        return None
    return datetime.fromtimestamp(value / 1000, tz=timezone.utc).date().isoformat()


def detect_trend(change: float | None) -> str:
    if change is None:
        return "unknown"
    if change > 0:
        return "up"
    if change < 0:
        return "down"
    return "flat"


def format_number(value):
    if value is None:
        return "n/a"
    if isinstance(value, float):
        return f"{value:.2f}"
    return str(value)

def fetch_stock_data(symbol: str):
    """Return a lightweight Polygon snapshot for one ticker."""
    client = PolygonClient.from_env()
    overview = client.get_ticker_overview(symbol).get("results") or {}
    prev_bar = client.get_previous_day_bar(symbol).get("results") or []
    bar = prev_bar[0] if prev_bar else {}

    close_price = bar.get("c")
    open_price = bar.get("o")
    change = None
    change_pct = None
    if isinstance(close_price, (int, float)) and isinstance(open_price, (int, float)):
        change = close_price - open_price
        if open_price:
            change_pct = round((change / open_price) * 100, 2)

    return {
        "symbol": symbol,
        "name": overview.get("name"),
        "updated_at": utc_now_iso(),
        "status": "live" if close_price is not None else "missing_data",
        "previous_trading_day": trading_day_from_epoch_ms(bar.get("t")),
        "price": close_price,
        "open": open_price,
        "high": bar.get("h"),
        "low": bar.get("l"),
        "volume": bar.get("v"),
        "vwap": bar.get("vw"),
        "trade_count": bar.get("n"),
        "market_cap": overview.get("market_cap"),
        "primary_exchange": overview.get("primary_exchange"),
        "change": change,
        "change_pct": change_pct,
        "trend": detect_trend(change),
        "source": "polygon",
    }


def write_stock_snapshot(symbol: str):
    """Write the stock snapshot to holdings/<symbol>/data.md."""
    root = Path(__file__).resolve().parent
    data_file = root / "data.md"
    try:
        snapshot = fetch_stock_data(symbol)
    except PolygonError as exc:
        snapshot = {
            "symbol": symbol,
            "updated_at": utc_now_iso(),
            "status": "error",
            "price": None,
            "trend": "unknown",
            "source": "polygon",
            "error": str(exc),
        }

    content_lines = [
        f"# {symbol} 数据快照",
        "",
        f"- updated_at: {snapshot.get('updated_at')}",
        f"- status: {snapshot.get('status')}",
        f"- source: {snapshot.get('source')}",
        f"- name: {snapshot.get('name')}",
        f"- previous_trading_day: {snapshot.get('previous_trading_day')}",
        f"- primary_exchange: {snapshot.get('primary_exchange')}",
        f"- price: {format_number(snapshot.get('price'))}",
        f"- open: {format_number(snapshot.get('open'))}",
        f"- high: {format_number(snapshot.get('high'))}",
        f"- low: {format_number(snapshot.get('low'))}",
        f"- volume: {format_number(snapshot.get('volume'))}",
        f"- vwap: {format_number(snapshot.get('vwap'))}",
        f"- trade_count: {format_number(snapshot.get('trade_count'))}",
        f"- change: {format_number(snapshot.get('change'))}",
        f"- change_pct: {format_number(snapshot.get('change_pct'))}%",
        f"- market_cap: {format_number(snapshot.get('market_cap'))}",
        f"- trend: {snapshot.get('trend')}",
    ]
    if "error" in snapshot:
        content_lines.append(f"- error: {snapshot['error']}")
    content_lines.append("")

    try:
        content = "\n".join(content_lines)
        data_file.write_text(content, encoding="utf-8")
        snapshot["write_status"] = "written"
    except OSError:
        snapshot["write_status"] = "skipped"
    return snapshot


if __name__ == "__main__":
    print(write_stock_snapshot("AAPL"))
