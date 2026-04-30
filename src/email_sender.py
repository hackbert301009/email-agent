"""SMTP-basierter E-Mail-Versand."""
from __future__ import annotations

import smtplib
import ssl
import time
from email.message import EmailMessage
from email.utils import formataddr

from config import settings
from src.email_generator import GeneratedEmail
from src.utils import log_sent_email


class EmailSender:
    """Versendet E-Mails über SMTP. Unterstützt Dry-Run."""

    def __init__(self) -> None:
        self._dry_run = settings.DRY_RUN

    def send_batch(self, emails: list[GeneratedEmail], logger) -> dict[str, int]:
        """Versendet alle freigegebenen E-Mails. Liefert Stats."""
        stats = {"sent": 0, "skipped": 0, "failed": 0}
        approved = [e for e in emails if e.approved]

        if not approved:
            logger.warning("Keine freigegebenen E-Mails zum Versand.")
            return stats

        logger.info(
            f"[bold]Beginne Versand:[/bold] {len(approved)} E-Mail(s) "
            f"{'[yellow](DRY-RUN)[/yellow]' if self._dry_run else ''}"
        )

        # Verbindung einmal aufbauen — effizienter und freundlicher zum Server
        if self._dry_run:
            for email in approved:
                self._dry_run_send(email, logger)
                stats["sent"] += 1
            return stats

        try:
            with self._connect() as smtp:
                for idx, email in enumerate(approved, start=1):
                    try:
                        self._send_one(smtp, email)
                        logger.info(
                            f"  [green]✓[/green] [{idx}/{len(approved)}] "
                            f"an {email.recipient_email}"
                        )
                        log_sent_email(email.recipient_email, email.subject, "sent")
                        stats["sent"] += 1
                    except Exception as exc:  # noqa: BLE001 — wir wollen alle Fehler loggen
                        logger.error(
                            f"  [red]✗[/red] [{idx}/{len(approved)}] "
                            f"an {email.recipient_email}: {exc}"
                        )
                        log_sent_email(
                            email.recipient_email, email.subject, "failed", str(exc)
                        )
                        stats["failed"] += 1

                    # Anti-Spam-Verzögerung
                    if idx < len(approved):
                        time.sleep(settings.SEND_DELAY_SECONDS)

        except Exception as exc:  # noqa: BLE001
            logger.error(f"[red]SMTP-Verbindung fehlgeschlagen:[/red] {exc}")
            stats["failed"] += len(approved) - stats["sent"]

        for email in emails:
            if not email.approved:
                stats["skipped"] += 1

        return stats

    def _connect(self) -> smtplib.SMTP:
        """Baut die SMTP-Verbindung auf."""
        smtp = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=30)
        smtp.ehlo()
        if settings.SMTP_USE_TLS:
            context = ssl.create_default_context()
            smtp.starttls(context=context)
            smtp.ehlo()
        smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        return smtp

    def _send_one(self, smtp: smtplib.SMTP, email: GeneratedEmail) -> None:
        """Versendet eine einzelne E-Mail."""
        msg = EmailMessage()
        msg["Subject"] = email.subject
        msg["From"] = formataddr((settings.SENDER_NAME, settings.SENDER_EMAIL))
        msg["To"] = email.recipient_email
        msg.set_content(email.body)

        smtp.send_message(msg)

    def _dry_run_send(self, email: GeneratedEmail, logger) -> None:
        """Simuliert den Versand."""
        logger.info(
            f"  [yellow]DRY-RUN[/yellow] → {email.recipient_email} "
            f"| Betreff: {email.subject}"
        )
        log_sent_email(email.recipient_email, email.subject, "dry-run")
