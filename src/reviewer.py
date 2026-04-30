"""Interaktive Review-Phase: Mails ansehen, bearbeiten, freigeben oder ablehnen."""
from __future__ import annotations

import questionary
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from src.email_generator import GeneratedEmail


class Reviewer:
    """Lässt den Nutzer alle generierten E-Mails reviewen."""

    def __init__(self) -> None:
        self._console = Console()

    def review_all(self, emails: list[GeneratedEmail]) -> list[GeneratedEmail]:
        """Geht alle E-Mails interaktiv mit dem Nutzer durch."""
        if not emails:
            return emails

        self._console.print(
            f"\n[bold cyan]📝 Review-Phase[/bold cyan] — "
            f"{len(emails)} E-Mail(s) wurden generiert.\n"
        )

        for idx, email in enumerate(emails, start=1):
            self._show_email(email, idx, len(emails))
            action = self._ask_action()

            if action == "approve":
                email.approved = True
                self._console.print("[green]✓ Freigegeben.[/green]\n")
            elif action == "reject":
                email.approved = False
                self._console.print("[red]✗ Abgelehnt — wird nicht versendet.[/red]\n")
            elif action == "edit":
                self._edit_email(email)
                email.approved = True
                self._console.print("[green]✓ Bearbeitet & freigegeben.[/green]\n")
            elif action == "approve_all_remaining":
                # Diese und alle restlichen freigeben
                email.approved = True
                for remaining in emails[idx:]:
                    remaining.approved = True
                self._console.print(
                    f"[green]✓ Diese und alle restlichen "
                    f"({len(emails) - idx + 1}) freigegeben.[/green]\n"
                )
                break
            elif action == "abort":
                self._console.print("[yellow]Review abgebrochen.[/yellow]\n")
                # Alle nicht expliziten bleiben auf approved=False
                break

        return emails

    def _show_email(self, email: GeneratedEmail, idx: int, total: int) -> None:
        """Zeigt eine E-Mail formatiert an."""
        header = Text()
        header.append(f"E-Mail {idx}/{total}\n", style="bold cyan")
        header.append("An:        ", style="dim")
        header.append(f"{email.recipient_email}\n")
        if email.recipient_name:
            header.append("Name:      ", style="dim")
            header.append(f"{email.recipient_name}\n")
        if email.recipient_organization:
            header.append("Org:       ", style="dim")
            header.append(f"{email.recipient_organization}\n")
        header.append("Betreff:   ", style="dim")
        header.append(f"{email.subject}", style="bold")

        self._console.print(Panel(header, border_style="cyan", padding=(0, 1)))
        self._console.print(Panel(email.body, border_style="dim", padding=(0, 1)))

    def _ask_action(self) -> str:
        """Fragt den Nutzer, was mit dieser E-Mail passieren soll."""
        return questionary.select(
            "Was möchtest du tun?",
            choices=[
                questionary.Choice("✓ Freigeben (versenden)", "approve"),
                questionary.Choice("✏️  Bearbeiten", "edit"),
                questionary.Choice("✗ Ablehnen (nicht versenden)", "reject"),
                questionary.Choice("⚡ Alle restlichen freigeben", "approve_all_remaining"),
                questionary.Choice("⏹  Review abbrechen", "abort"),
            ],
        ).ask() or "reject"

    def _edit_email(self, email: GeneratedEmail) -> None:
        """Lässt den Nutzer Betreff und Body bearbeiten."""
        new_subject = questionary.text(
            "Betreff:",
            default=email.subject,
        ).ask()
        if new_subject is not None:
            email.subject = new_subject.strip() or email.subject

        self._console.print(
            "[dim]Body bearbeiten — die aktuelle Fassung wird in deinem Editor "
            "geöffnet (oder gib Text direkt ein).[/dim]"
        )
        new_body = questionary.text(
            "Body (mehrzeilig — leer lassen, um Original zu behalten):",
            multiline=True,
            default=email.body,
        ).ask()
        if new_body is not None and new_body.strip():
            email.body = new_body.strip()
