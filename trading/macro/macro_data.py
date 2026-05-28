"""Placeholder for macro data collection.

最小版本只更新一个极简宏观快照。
"""

from pathlib import Path
from datetime import datetime, timezone


def collect_macro_data():
    """Return a minimal macro snapshot."""
    return {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "status": "placeholder",
        "signal": "neutral",
        "notes": "macro data collection not implemented yet",
    }


def write_macro_snapshot():
    """Write the macro snapshot to macro/data.md."""
    root = Path(__file__).resolve().parent
    data_file = root / "data.md"
    snapshot = collect_macro_data()
    content = "\n".join(
        [
            "# 宏观快照",
            "",
            f"- updated_at: {snapshot['updated_at']}",
            f"- status: {snapshot['status']}",
            f"- signal: {snapshot['signal']}",
            f"- notes: {snapshot['notes']}",
            "",
        ]
    )
    try:
        data_file.write_text(content, encoding="utf-8")
        snapshot["write_status"] = "written"
    except OSError:
        snapshot["write_status"] = "skipped"
    return snapshot


if __name__ == "__main__":
    print(write_macro_snapshot())
