"""Nichang application entry point."""

from __future__ import annotations

import argparse
from typing import Optional

from .app import NichangApp


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Nichang productivity toolkit")
    parser.add_argument(
        "--data",
        help="Path to the storage file used for persisting records and settings.",
    )
    parser.add_argument(
        "--theme",
        help="Optional ttk theme override to apply on startup.",
    )
    return parser.parse_args(argv)


def run(argv: Optional[list[str]] = None) -> None:
    """Execute the Tkinter event loop."""

    options = parse_args(argv)
    app = NichangApp(data_path=options.data, theme=options.theme)
    app.mainloop()


if __name__ == "__main__":  # pragma: no cover - manual entry point
    run()
