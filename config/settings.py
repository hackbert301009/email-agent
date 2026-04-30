"""Globale Konfiguration und Pfade."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# Projekt-Wurzel
ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT_DIR / "config"
PROFILES_DIR = CONFIG_DIR / "profiles"
TEMPLATES_DIR = ROOT_DIR / "templates"
DATA_DIR = ROOT_DIR / "data"
LOGS_DIR = ROOT_DIR / "logs"

# .env laden
load_dotenv(ROOT_DIR / ".env")


# ----- KI-Provider -----
AI_PROVIDER = os.getenv("AI_PROVIDER", "groq").lower().strip()
AI_MODEL = os.getenv("AI_MODEL", "").strip() or None

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()

DEFAULT_MODELS = {
    "groq": "llama-3.3-70b-versatile",
    "anthropic": "claude-sonnet-4-5",
    "openai": "gpt-4o-mini",
}


# ----- SMTP -----
SMTP_HOST = os.getenv("SMTP_HOST", "").strip()
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "").strip()
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
SMTP_USE_TLS = os.getenv("SMTP_USE_TLS", "true").lower() == "true"

SENDER_NAME = os.getenv("SENDER_NAME", "").strip()
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "").strip() or SMTP_USER


# ----- Verhalten -----
SEND_DELAY_SECONDS = int(os.getenv("SEND_DELAY_SECONDS", "3"))
DRY_RUN = os.getenv("DRY_RUN", "false").lower() == "true"
LOG_LANGUAGE = os.getenv("LOG_LANGUAGE", "de").lower()


def get_active_model() -> str:
    """Aktives Modell zurückgeben, abhängig vom Provider."""
    return AI_MODEL or DEFAULT_MODELS.get(AI_PROVIDER, "")


def validate() -> list[str]:
    """Konfiguration validieren. Gibt Liste an Fehlermeldungen zurück."""
    errors: list[str] = []

    if AI_PROVIDER not in DEFAULT_MODELS:
        errors.append(
            f"AI_PROVIDER='{AI_PROVIDER}' ist ungültig. "
            f"Erlaubt: {', '.join(DEFAULT_MODELS.keys())}"
        )

    api_keys = {
        "groq": GROQ_API_KEY,
        "anthropic": ANTHROPIC_API_KEY,
        "openai": OPENAI_API_KEY,
    }
    if AI_PROVIDER in api_keys and not api_keys[AI_PROVIDER]:
        errors.append(
            f"Kein API-Key für Provider '{AI_PROVIDER}' gesetzt. "
            f"Bitte {AI_PROVIDER.upper()}_API_KEY in .env eintragen."
        )

    if not DRY_RUN:
        if not SMTP_HOST:
            errors.append("SMTP_HOST fehlt in .env")
        if not SMTP_USER:
            errors.append("SMTP_USER fehlt in .env")
        if not SMTP_PASSWORD:
            errors.append("SMTP_PASSWORD fehlt in .env")
        if not SENDER_EMAIL:
            errors.append("SENDER_EMAIL (oder SMTP_USER) fehlt in .env")

    return errors
