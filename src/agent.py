"""Orchestriert den gesamten Workflow: Profil → Input → Generierung → Review → Versand."""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

import questionary
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from config import settings
from src.ai_provider import build_provider
from src.email_generator import EmailGenerator, GeneratedEmail, Recipient
from src.email_sender import EmailSender
from src.reviewer import Reviewer
from src.style_manager import StyleManager
from src.utils import is_valid_email, load_json, setup_logger


class EmailAgent:
    """Hauptklasse — führt den Workflow von Anfang bis Ende."""

    def __init__(self) -> None:
        self._console = Console()
        self._logger = setup_logger()
        self._styles = StyleManager()

    # ---------- Workflow ----------

    def run(self) -> None:
        """Führt den kompletten Workflow aus."""
        self._print_header()

        # 1) Konfiguration prüfen
        errors = settings.validate()
        if errors:
            self._console.print("[red]⚠ Konfigurationsfehler:[/red]")
            for err in errors:
                self._console.print(f"  • {err}")
            self._console.print(
                "\n[dim]Bitte .env-Datei prüfen "
                "(siehe .env.example und docs/SETUP.md).[/dim]"
            )
            return

        # 2) Profil wählen
        profile = self._select_profile()
        if not profile:
            return
        self._logger.info(f"Profil geladen: [bold]{profile['company']['name']}[/bold]")

        # 3) Zielgruppe definieren
        target = self._ask_target_audience(profile)
        if not target:
            return

        # 4) Anzahl
        count = self._ask_count()
        if count <= 0:
            return

        # 5) Stil wählen
        style_key = self._ask_style(profile, target)
        if not style_key:
            return
        style = self._styles.get(style_key)

        # 6) Sprache wählen
        language = self._ask_language(profile)

        # 7) Empfänger laden
        recipients = self._load_recipients(count)
        if not recipients:
            self._console.print("[yellow]Keine Empfänger angegeben — Abbruch.[/yellow]")
            return

        # 8) Call-to-Action bestätigen oder anpassen
        cta = self._ask_call_to_action(profile)

        # 9) Zusammenfassung & Bestätigung
        self._show_summary(profile, target, style, language, recipients, cta)
        if not questionary.confirm("Generierung jetzt starten?", default=True).ask():
            return

        # 10) Generierung
        emails = self._generate_emails(
            profile=profile,
            recipients=recipients,
            target=target,
            style=style,
            language=language,
            call_to_action=cta,
        )

        if not emails:
            self._console.print("[red]Es konnten keine E-Mails generiert werden.[/red]")
            return

        # 11) Review
        emails = Reviewer().review_all(emails)

        # 12) Versand
        approved_count = sum(1 for e in emails if e.approved)
        if approved_count == 0:
            self._console.print("[yellow]Keine E-Mails freigegeben — kein Versand.[/yellow]")
            return

        if not questionary.confirm(
            f"{approved_count} freigegebene E-Mail(s) jetzt versenden"
            f"{' (DRY-RUN)' if settings.DRY_RUN else ''}?",
            default=False,
        ).ask():
            self._console.print("[yellow]Versand abgebrochen.[/yellow]")
            return

        sender = EmailSender()
        stats = sender.send_batch(emails, self._logger)

        # 13) Abschluss
        self._show_stats(stats)

    # ---------- Schritte ----------

    def _print_header(self) -> None:
        self._console.print(
            Panel.fit(
                "[bold cyan]📧 E-Mail-Agent[/bold cyan]\n"
                "[dim]KI-gestützte Akquise-E-Mails — individuell · prüfbar · versendbar[/dim]",
                border_style="cyan",
            )
        )

    def _select_profile(self) -> dict[str, Any] | None:
        """Lässt den Nutzer ein Unternehmensprofil aus config/profiles wählen."""
        profile_files = sorted(
            p for p in settings.PROFILES_DIR.glob("*.json")
            if not p.name.startswith("_")
        )
        if not profile_files:
            self._console.print(
                "[red]Keine Profile in config/profiles/ gefunden.[/red]"
            )
            return None

        choices = [
            questionary.Choice(p.stem.replace("_", " ").title(), str(p))
            for p in profile_files
        ]
        selected = questionary.select(
            "Welches Unternehmensprofil verwenden?", choices=choices
        ).ask()

        if not selected:
            return None
        return load_json(Path(selected))

    def _ask_target_audience(self, profile: dict[str, Any]) -> dict[str, Any] | None:
        """Zielgruppe wählen oder frei eintippen."""
        predefined = profile.get("target_audiences", {})

        choices: list[Any] = []
        for key, data in predefined.items():
            choices.append(questionary.Choice(data["label"], key))
        choices.append(questionary.Choice("➕ Eigene Zielgruppe frei eingeben", "_custom"))

        chosen = questionary.select(
            "An welche Zielgruppe sollen die E-Mails gehen?", choices=choices
        ).ask()

        if not chosen:
            return None

        if chosen == "_custom":
            label = questionary.text(
                "Beschreibe die Zielgruppe (z.B. 'QM-Leiter in Krankenhäusern in NRW'):"
            ).ask()
            if not label:
                return None
            pain_input = questionary.text(
                "Welche Herausforderungen hat diese Zielgruppe? "
                "(Komma-getrennt — Enter überspringt)",
                default="",
            ).ask() or ""
            pain_points = [p.strip() for p in pain_input.split(",") if p.strip()]
            return {
                "label": label,
                "pain_points": pain_points,
                "tone_recommendation": None,
            }

        return predefined[chosen]

    def _ask_count(self) -> int:
        """Wie viele E-Mails sollen erzeugt werden?"""
        answer = questionary.text(
            "Wie viele E-Mails sollen erzeugt werden?",
            default="5",
            validate=lambda v: v.isdigit() and int(v) > 0 or "Bitte eine positive Zahl eingeben.",
        ).ask()
        return int(answer) if answer else 0

    def _ask_style(self, profile: dict[str, Any], target: dict[str, Any]) -> str | None:
        """Sprachstil wählen."""
        recommended = target.get("tone_recommendation")
        choices = []
        for label, key in self._styles.choices():
            if key == recommended:
                label = f"⭐ {label} [empfohlen]"
            choices.append(questionary.Choice(label, key))
        return questionary.select("Welcher Sprachstil?", choices=choices).ask()

    def _ask_language(self, profile: dict[str, Any]) -> str:
        """Sprache wählen."""
        default_lang = profile.get("company", {}).get("default_language", "de")
        return questionary.select(
            "In welcher Sprache?",
            choices=[
                questionary.Choice("Deutsch", "de"),
                questionary.Choice("Englisch", "en"),
                questionary.Choice("Französisch", "fr"),
                questionary.Choice("Spanisch", "es"),
            ],
            default=default_lang,
        ).ask() or default_lang

    def _load_recipients(self, count: int) -> list[Recipient]:
        """Empfänger aus CSV laden oder direkt eingeben lassen."""
        method = questionary.select(
            "Woher kommen die Empfänger?",
            choices=[
                questionary.Choice("📄 Aus CSV-Datei laden", "csv"),
                questionary.Choice("⌨️  Direkt eingeben", "manual"),
            ],
        ).ask()

        if method == "csv":
            return self._load_from_csv(count)
        return self._enter_manually(count)

    def _load_from_csv(self, count: int) -> list[Recipient]:
        """CSV mit Spalten email,name,organization einlesen."""
        path_str = questionary.path(
            "Pfad zur CSV (Spalten: email,name,organization):"
        ).ask()
        if not path_str:
            return []

        path = Path(path_str).expanduser()
        if not path.exists():
            self._console.print(f"[red]Datei nicht gefunden: {path}[/red]")
            return []

        recipients: list[Recipient] = []
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Spaltennamen tolerant behandeln
                normalized = {k.lower().strip(): (v or "").strip() for k, v in row.items() if k}
                rec = Recipient.from_dict(normalized)
                if not is_valid_email(rec.email):
                    self._console.print(
                        f"[yellow]⚠ Ungültige E-Mail übersprungen: {rec.email!r}[/yellow]"
                    )
                    continue
                recipients.append(rec)
                if len(recipients) >= count:
                    break

        self._logger.info(f"{len(recipients)} Empfänger aus CSV geladen.")
        return recipients

    def _enter_manually(self, count: int) -> list[Recipient]:
        """Empfänger interaktiv eintippen."""
        recipients: list[Recipient] = []
        self._console.print(
            f"[dim]Gib bis zu {count} Empfänger ein. Leere E-Mail beendet die Eingabe.[/dim]"
        )
        for i in range(count):
            email = questionary.text(f"E-Mail {i+1}/{count}:").ask()
            if not email:
                break
            email = email.strip()
            if not is_valid_email(email):
                self._console.print(f"[red]Ungültig — übersprungen.[/red]")
                continue
            name = questionary.text("  Name (optional):", default="").ask() or ""
            org = questionary.text("  Organisation (optional):", default="").ask() or ""
            recipients.append(Recipient(email=email, name=name.strip(), organization=org.strip()))
        return recipients

    def _ask_call_to_action(self, profile: dict[str, Any]) -> str:
        """CTA bestätigen oder anpassen."""
        default_cta = profile.get(
            "default_call_to_action",
            "Hätten Sie Interesse an einem kurzen Gespräch?",
        )
        return questionary.text(
            "Handlungsaufforderung am Ende der E-Mail:",
            default=default_cta,
        ).ask() or default_cta

    def _show_summary(
        self,
        profile: dict[str, Any],
        target: dict[str, Any],
        style: Any,
        language: str,
        recipients: list[Recipient],
        cta: str,
    ) -> None:
        """Übersicht vor der Generierung."""
        table = Table(title="Zusammenfassung", show_header=False, border_style="cyan")
        table.add_column(style="dim")
        table.add_column()
        table.add_row("Unternehmen", profile["company"]["name"])
        table.add_row("Zielgruppe", target["label"])
        table.add_row("Stil", style.name)
        table.add_row("Sprache", language.upper())
        table.add_row("Anzahl Empfänger", str(len(recipients)))
        table.add_row("CTA", cta[:80] + ("…" if len(cta) > 80 else ""))
        self._console.print(table)

    def _generate_emails(
        self,
        *,
        profile: dict[str, Any],
        recipients: list[Recipient],
        target: dict[str, Any],
        style: Any,
        language: str,
        call_to_action: str,
    ) -> list[GeneratedEmail]:
        """Generiert eine E-Mail pro Empfänger."""
        try:
            provider = build_provider()
        except Exception as exc:  # noqa: BLE001
            self._logger.error(f"Provider-Initialisierung fehlgeschlagen: {exc}")
            return []

        self._logger.info(f"KI-Provider: [bold]{provider.name}[/bold]")
        generator = EmailGenerator(provider, profile)
        emails: list[GeneratedEmail] = []

        with self._console.status(
            "[cyan]Generiere E-Mails…[/cyan]", spinner="dots"
        ) as status:
            for idx, rec in enumerate(recipients, start=1):
                status.update(f"[cyan]Generiere {idx}/{len(recipients)} → {rec.email}[/cyan]")
                try:
                    email = generator.generate_one(
                        recipient=rec,
                        target_audience=target["label"],
                        pain_points=target.get("pain_points", []),
                        style=style,
                        language=language,
                        call_to_action=call_to_action,
                    )
                    emails.append(email)
                except Exception as exc:  # noqa: BLE001
                    self._logger.error(
                        f"Fehler bei {rec.email}: {exc}"
                    )

        self._logger.info(f"[green]{len(emails)}/{len(recipients)}[/green] erfolgreich generiert.")
        return emails

    def _show_stats(self, stats: dict[str, int]) -> None:
        """Endstatistik."""
        table = Table(title="Versand abgeschlossen", border_style="green")
        table.add_column("Status", style="bold")
        table.add_column("Anzahl", justify="right")
        table.add_row("[green]Versendet[/green]", str(stats.get("sent", 0)))
        table.add_row("[red]Fehler[/red]", str(stats.get("failed", 0)))
        table.add_row("[dim]Übersprungen[/dim]", str(stats.get("skipped", 0)))
        self._console.print(table)
        self._console.print(
            f"[dim]Detail-Log: {settings.LOGS_DIR}/[/dim]"
        )
