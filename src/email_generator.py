"""Generiert individuelle Akquise-E-Mails über die KI."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

from config import settings
from src.ai_provider import AIProvider
from src.style_manager import Style


@dataclass
class GeneratedEmail:
    """Eine generierte E-Mail."""
    recipient_email: str
    recipient_name: str
    recipient_organization: str
    subject: str
    body: str
    approved: bool = False


@dataclass
class Recipient:
    """Ein Empfänger-Datensatz."""
    email: str
    name: str = ""
    organization: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, str]) -> "Recipient":
        return cls(
            email=str(data.get("email", "")).strip(),
            name=str(data.get("name", "")).strip(),
            organization=str(data.get("organization", "")).strip(),
        )


class EmailGenerator:
    """Erzeugt mit Hilfe der KI individuelle E-Mails."""

    def __init__(self, provider: AIProvider, profile: dict[str, Any]) -> None:
        self._provider = provider
        self._profile = profile
        self._template = (settings.TEMPLATES_DIR / "prompt_template.md").read_text(
            encoding="utf-8"
        )

    def generate_one(
        self,
        *,
        recipient: Recipient,
        target_audience: str,
        pain_points: list[str],
        style: Style,
        language: str,
        call_to_action: str,
    ) -> GeneratedEmail:
        """Erzeugt eine E-Mail für einen Empfänger."""
        company = self._profile["company"]

        bullet = lambda items: "\n".join(f"- {x}" for x in items) if items else "- (keine spezifischen)"

        prompt = self._template.format(
            company_name=company["name"],
            company_industry=company.get("industry", ""),
            company_tagline=company.get("tagline", ""),
            value_propositions=bullet(self._profile.get("value_propositions", [])),
            style_name=style.name,
            style_description=style.description,
            style_instructions=style.instructions,
            target_audience=target_audience,
            pain_points=bullet(pain_points),
            recipient_name=recipient.name or "(unbekannt)",
            recipient_organization=recipient.organization or "(unbekannt)",
            language=language,
            call_to_action=call_to_action,
        )

        system_prompt = (
            "Du bist ein präziser, professioneller B2B-Texter. "
            "Du antwortest immer ausschließlich mit gültigem JSON in genau dem geforderten Format. "
            "Niemals mit Markdown-Codeblöcken, niemals mit erläuterndem Text davor oder danach."
        )

        raw = self._provider.generate(
            system_prompt=system_prompt,
            user_prompt=prompt,
            temperature=0.85,  # leichte Varianz für Individualität
        )

        subject, body = self._parse_response(raw)

        # Signatur anhängen
        body = self._append_signature(body)

        return GeneratedEmail(
            recipient_email=recipient.email,
            recipient_name=recipient.name,
            recipient_organization=recipient.organization,
            subject=subject,
            body=body,
        )

    def _parse_response(self, raw: str) -> tuple[str, str]:
        """JSON-Antwort robust parsen — auch wenn die KI Markdown drumherum gepackt hat."""
        cleaned = raw.strip()

        # Markdown-Codeblöcke entfernen
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

        # Erstes vollständiges JSON-Objekt suchen (Greedy bis zur letzten })
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if not match:
            raise ValueError(
                f"KI-Antwort enthält kein JSON-Objekt:\n---\n{raw}\n---"
            )

        try:
            parsed = json.loads(match.group(0))
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"KI-Antwort ist kein gültiges JSON ({exc}):\n---\n{raw}\n---"
            ) from exc

        subject = str(parsed.get("subject", "")).strip()
        body = str(parsed.get("body", "")).strip()

        if not subject or not body:
            raise ValueError(
                f"KI-Antwort hat leeren Betreff oder Body:\n{parsed}"
            )

        return subject, body

    def _append_signature(self, body: str) -> str:
        """Fügt die Signatur aus dem Profil an, falls vorhanden."""
        sig_data = self._profile.get("signature", {})
        if not sig_data or not sig_data.get("name"):
            return body

        # Falls der Body bereits "Mit freundlichen Grüßen" o.ä. enthält,
        # KI-Schluss bleibt — wir hängen nur die strukturierte Signatur an.
        lines = ["", "—"]
        if sig_data.get("name"):
            lines.append(sig_data["name"])
        if sig_data.get("position"):
            lines.append(sig_data["position"])
        company_name = self._profile.get("company", {}).get("name", "")
        if company_name:
            lines.append(company_name)
        if sig_data.get("phone"):
            lines.append(f"Tel.: {sig_data['phone']}")
        if sig_data.get("email"):
            lines.append(sig_data["email"])
        if sig_data.get("website"):
            lines.append(sig_data["website"])

        return body.rstrip() + "\n" + "\n".join(lines)
