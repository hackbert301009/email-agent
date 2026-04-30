"""Grundlegende Tests für den E-Mail-Agent."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

# Pfad-Setup
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.email_generator import EmailGenerator, GeneratedEmail, Recipient
from src.style_manager import StyleManager
from src.utils import is_valid_email


# ---------- E-Mail-Validierung ----------

class TestEmailValidation:
    def test_valid_emails(self):
        for email in [
            "test@example.com",
            "user.name@firma.de",
            "user+tag@example.co.uk",
            "first.last123@sub.domain.org",
        ]:
            assert is_valid_email(email), f"Sollte gültig sein: {email}"

    def test_invalid_emails(self):
        for email in [
            "",
            "no-at-sign.de",
            "@example.com",
            "user@",
            "user@.com",
            "user @example.com",
            None,
        ]:
            assert not is_valid_email(email or ""), f"Sollte ungültig sein: {email}"


# ---------- Style Manager ----------

class TestStyleManager:
    def test_styles_load(self):
        sm = StyleManager()
        styles = sm.list_styles()
        assert len(styles) > 0
        # Kernstile vorhanden
        keys = {s.key for s in styles}
        assert "professional" in keys
        assert "formal" in keys
        assert "technical" in keys

    def test_get_style(self):
        sm = StyleManager()
        style = sm.get("professional")
        assert style.name
        assert style.instructions
        assert style.key == "professional"

    def test_get_unknown_style_raises(self):
        sm = StyleManager()
        with pytest.raises(KeyError):
            sm.get("does_not_exist")


# ---------- Recipient ----------

class TestRecipient:
    def test_from_dict_full(self):
        rec = Recipient.from_dict({
            "email": "test@example.com",
            "name": "Max Mustermann",
            "organization": "Beispiel GmbH",
        })
        assert rec.email == "test@example.com"
        assert rec.name == "Max Mustermann"
        assert rec.organization == "Beispiel GmbH"

    def test_from_dict_minimal(self):
        rec = Recipient.from_dict({"email": "only@example.com"})
        assert rec.email == "only@example.com"
        assert rec.name == ""
        assert rec.organization == ""


# ---------- E-Mail-Generator: JSON-Parsing ----------

class TestResponseParsing:
    """Testet, dass der Generator KI-Antworten in verschiedenen Formaten robust parst."""

    @pytest.fixture
    def generator(self):
        # Dummy-Profil und -Provider — wir testen nur _parse_response
        profile = {
            "company": {"name": "Test", "industry": "Test"},
            "value_propositions": [],
            "signature": {},
        }

        class DummyProvider:
            name = "dummy"
            def generate(self, *a, **kw): return ""

        # _parse_response erfordert kein echtes Template, aber das Lesen geht über __init__
        # also Template-Datei muss existieren
        return EmailGenerator(DummyProvider(), profile)

    def test_parse_clean_json(self, generator):
        raw = '{"subject": "Hallo", "body": "Sehr geehrte..."}'
        subject, body = generator._parse_response(raw)
        assert subject == "Hallo"
        assert body == "Sehr geehrte..."

    def test_parse_with_markdown_codeblock(self, generator):
        raw = '```json\n{"subject": "Test", "body": "Body-Text"}\n```'
        subject, body = generator._parse_response(raw)
        assert subject == "Test"
        assert body == "Body-Text"

    def test_parse_with_extra_text(self, generator):
        raw = 'Hier ist die E-Mail:\n{"subject": "S", "body": "B"}\nFertig.'
        subject, body = generator._parse_response(raw)
        assert subject == "S"
        assert body == "B"

    def test_parse_invalid_raises(self, generator):
        with pytest.raises(ValueError):
            generator._parse_response("Kein JSON hier.")

    def test_parse_missing_fields_raises(self, generator):
        with pytest.raises(ValueError):
            generator._parse_response('{"subject": "", "body": ""}')


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
