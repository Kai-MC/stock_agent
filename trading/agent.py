"""Minimal stock selection agent scaffold.

This file only defines the architecture skeleton.
"""

from dataclasses import dataclass, field
from importlib import import_module
from pathlib import Path
import sys


@dataclass
class StockSelectionAgent:
    root: Path = field(default_factory=lambda: Path(__file__).resolve().parent)
    watchlist: list[str] = field(default_factory=lambda: ["AAPL"])

    def load_knowledge(self) -> str:
        return (self.root / "knowledge.md").read_text(encoding="utf-8")

    def load_rules(self) -> str:
        return (self.root / "claude.md").read_text(encoding="utf-8")

    def update_macro(self):
        project_root = self.root.parent
        if str(project_root) not in sys.path:
            sys.path.insert(0, str(project_root))
        module = import_module("trading.macro.macro_data")
        return module.write_macro_snapshot()

    def update_stock(self, symbol: str):
        project_root = self.root.parent
        if str(project_root) not in sys.path:
            sys.path.insert(0, str(project_root))
        module = import_module(f"trading.holdings.{symbol}.fetch_data")
        return module.write_stock_snapshot(symbol)

    def run_once(self):
        return {
            "knowledge": self.load_knowledge(),
            "rules": self.load_rules(),
            "watchlist": self.watchlist,
            "macro": self.update_macro(),
            "stocks": [self.update_stock(symbol) for symbol in self.watchlist],
        }


if __name__ == "__main__":
    agent = StockSelectionAgent()
    print(agent.run_once())
