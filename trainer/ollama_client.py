"""Thin wrapper around the ollama client so the rest of the code stays clean."""
from __future__ import annotations

from typing import Any

import ollama

from .config import Config


class OllamaCoach:
    def __init__(self, config: Config):
        self.config = config
        self.client = ollama.Client(host=config.host)

    def chat(self, messages: list[dict], tools: list[dict] | None = None) -> dict:
        return self.client.chat(
            model=self.config.model,
            messages=messages,
            tools=tools,
            options=self.config.options,
        )

    def quick(self, prompt: str, system: str | None = None) -> str:
        """One-shot completion used by the summarizer."""
        msgs = []
        if system:
            msgs.append({"role": "system", "content": system})
        msgs.append({"role": "user", "content": prompt})
        resp = self.client.chat(model=self.config.model, messages=msgs, options=self.config.options)
        return _extract_text(resp)


def _extract_text(resp: Any) -> str:
    msg = resp["message"] if isinstance(resp, dict) else resp.message
    if isinstance(msg, dict):
        return msg.get("content", "") or ""
    return getattr(msg, "content", "") or ""
