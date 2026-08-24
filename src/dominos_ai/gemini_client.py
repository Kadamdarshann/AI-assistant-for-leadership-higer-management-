"""Minimal Gemini REST client used for optional response polishing."""

from __future__ import annotations

import json
import logging
import urllib.error
import urllib.request
from dataclasses import dataclass


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class GeminiClient:
    """Small Gemini API wrapper.

    The application does not depend on Gemini for database correctness. It only uses Gemini,
    when configured, to polish already-computed answers into natural language.
    """

    api_key: str
    model: str
    timeout_seconds: int = 20

    def generate_text(self, prompt: str) -> str | None:
        """Generate text with Gemini, returning None if the call fails."""

        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent?key={self.api_key}"
        )
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt},
                    ]
                }
            ]
        }
        request = urllib.request.Request(
            url=url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                body = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            logger.warning("Gemini response generation failed: %s", exc)
            return None

        try:
            return body["candidates"][0]["content"]["parts"][0]["text"].strip()
        except (KeyError, IndexError, TypeError) as exc:
            logger.warning("Gemini response did not match expected shape: %s", exc)
            return None

