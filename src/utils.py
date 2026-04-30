"""Hilfsfunktionen: Logging, E-Mail-Validierung, JSON-IO."""
from __future__ import annotations

import json
import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from rich.logging import RichHandler

from config import settings


# E-Mail-Validierung — pragmatisches RFC-5322-Light
_EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
)


def is_valid_email(email: str) -> bool:
    """Prüft, ob die Adresse syntaktisch gültig ist."""
    if not email or not isinstance(email, str):
        return False
    return bool(_EMAIL_RE.match(email.strip()))


def setup_logger(name: str = "email_agent") -> logging.Logger:
    """Richtet einen schönen Logger ein, der zugleich in Datei schreibt."""
    settings.LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_file = settings.LOGS_DIR / f"agent_{datetime.now():%Y-%m-%d}.log"

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # Bereits konfiguriert? — nicht doppeln
    if logger.handlers:
        return logger

    # Konsole (rich)
    console_handler = RichHandler(
        rich_tracebacks=True,
        show_path=False,
        show_time=True,
        markup=True,
    )
    console_handler.setLevel(logging.INFO)

    # Datei
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(
        logging.Formatter(
            "%(asctime)s | %(levelname)-7s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger


def load_json(path: Path) -> dict[str, Any]:
    """Lädt eine JSON-Datei und liefert ein Dict."""
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json(data: Any, path: Path) -> None:
    """Speichert Daten als formatierte JSON-Datei."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def log_sent_email(recipient: str, subject: str, status: str, error: str = "") -> None:
    """Schreibt einen Eintrag ins Versand-Journal (JSON-Lines)."""
    settings.LOGS_DIR.mkdir(parents=True, exist_ok=True)
    journal = settings.LOGS_DIR / f"sent_{datetime.now():%Y-%m}.jsonl"

    entry = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "recipient": recipient,
        "subject": subject,
        "status": status,
        "error": error,
    }
    with journal.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
