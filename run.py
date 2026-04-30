#!/usr/bin/env python3
"""Einstiegspunkt für den E-Mail-Agent.

Nutzung:
    python run.py
"""
from __future__ import annotations

import sys

from rich.console import Console

from src.agent import EmailAgent


def main() -> int:
    console = Console()
    try:
        agent = EmailAgent()
        agent.run()
        return 0
    except KeyboardInterrupt:
        console.print("\n[yellow]Abgebrochen.[/yellow]")
        return 130
    except Exception as exc:  # noqa: BLE001
        console.print(f"\n[red bold]Unerwarteter Fehler:[/red bold] {exc}")
        console.print_exception()
        return 1


if __name__ == "__main__":
    sys.exit(main())
