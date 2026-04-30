"""KI-Provider-Abstraktion: Groq / Anthropic / OpenAI hinter einer einheitlichen API."""
from __future__ import annotations

from abc import ABC, abstractmethod

from config import settings


class AIProvider(ABC):
    """Abstrakte Basis aller KI-Provider."""

    @abstractmethod
    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.8) -> str:
        """Sendet Prompt an die KI und liefert die Antwort als String."""
        raise NotImplementedError

    @property
    @abstractmethod
    def name(self) -> str:
        """Anzeigename des Providers."""
        raise NotImplementedError


class GroqProvider(AIProvider):
    """Groq — kostenlos und sehr schnell. https://console.groq.com"""

    def __init__(self, api_key: str, model: str) -> None:
        from groq import Groq  # lazy import
        self._client = Groq(api_key=api_key)
        self._model = model

    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.8) -> str:
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=1500,
        )
        content = response.choices[0].message.content
        return (content or "").strip()

    @property
    def name(self) -> str:
        return f"Groq ({self._model})"


class AnthropicProvider(AIProvider):
    """Anthropic Claude."""

    def __init__(self, api_key: str, model: str) -> None:
        from anthropic import Anthropic  # lazy import
        self._client = Anthropic(api_key=api_key)
        self._model = model

    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.8) -> str:
        message = self._client.messages.create(
            model=self._model,
            max_tokens=1500,
            temperature=temperature,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        # Antwort kann mehrere Content-Blöcke enthalten
        text_parts = [
            block.text for block in message.content if getattr(block, "type", "") == "text"
        ]
        return "\n".join(text_parts).strip()

    @property
    def name(self) -> str:
        return f"Anthropic ({self._model})"


class OpenAIProvider(AIProvider):
    """OpenAI GPT."""

    def __init__(self, api_key: str, model: str) -> None:
        from openai import OpenAI  # lazy import
        self._client = OpenAI(api_key=api_key)
        self._model = model

    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.8) -> str:
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=1500,
        )
        content = response.choices[0].message.content
        return (content or "").strip()

    @property
    def name(self) -> str:
        return f"OpenAI ({self._model})"


def build_provider() -> AIProvider:
    """Erzeugt den in .env konfigurierten Provider."""
    provider_name = settings.AI_PROVIDER
    model = settings.get_active_model()

    if provider_name == "groq":
        return GroqProvider(settings.GROQ_API_KEY, model)
    if provider_name == "anthropic":
        return AnthropicProvider(settings.ANTHROPIC_API_KEY, model)
    if provider_name == "openai":
        return OpenAIProvider(settings.OPENAI_API_KEY, model)

    raise ValueError(
        f"Unbekannter AI-Provider '{provider_name}'. "
        f"Erlaubt: groq, anthropic, openai"
    )
