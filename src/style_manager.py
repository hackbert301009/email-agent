"""Verwaltung der Sprachstile."""
from __future__ import annotations

from dataclasses import dataclass

from config import settings
from src.utils import load_json


@dataclass(frozen=True)
class Style:
    """Ein Sprachstil mit allen Anweisungen für die KI."""
    key: str
    name: str
    description: str
    instructions: str
    salutation_example: str
    closing_example: str


class StyleManager:
    """Lädt verfügbare Sprachstile aus styles.json."""

    def __init__(self) -> None:
        self._styles: dict[str, Style] = {}
        self._load()

    def _load(self) -> None:
        data = load_json(settings.CONFIG_DIR / "styles.json")
        for key, payload in data.items():
            self._styles[key] = Style(
                key=key,
                name=payload["name"],
                description=payload["description"],
                instructions=payload["instructions"],
                salutation_example=payload.get("salutation_example", ""),
                closing_example=payload.get("closing_example", ""),
            )

    def list_styles(self) -> list[Style]:
        """Alle Stile."""
        return list(self._styles.values())

    def get(self, key: str) -> Style:
        """Stil per Schlüssel laden."""
        if key not in self._styles:
            raise KeyError(
                f"Sprachstil '{key}' nicht gefunden. "
                f"Verfügbar: {', '.join(self._styles.keys())}"
            )
        return self._styles[key]

    def choices(self) -> list[tuple[str, str]]:
        """(label, value)-Paare für interaktive Auswahl."""
        return [
            (f"{s.name} — {s.description}", s.key)
            for s in self._styles.values()
        ]
