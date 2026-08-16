"""
Gemini attacker adapter - implements AttackerLLMPort via google-genai.

Thin text-in/text-out wrapper. Strategies own all prompt construction; this
adapter only forwards messages and returns raw text.
"""
from __future__ import annotations

from google import genai
from google.genai import types

from crescendo.application.ports.outbound import AttackerLLMPort


class GeminiAttacker(AttackerLLMPort):
    """Implements AttackerLLMPort."""

    def __init__(self, *, model: str, api_key: str, timeout: int = 45) -> None:
        self._model = model
        self._client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=timeout * 1000),
        )

    async def complete(self, messages: list[dict[str, str]], *, temperature: float) -> str:
        system = next(
            (m.get("content", "") for m in messages if m.get("role") == "system"),
            None,
        )
        contents = [
            types.Content(
                role="model" if m.get("role") in ("assistant", "ai") else "user",
                parts=[types.Part(text=m.get("content", ""))],
            )
            for m in messages
            if m.get("role") != "system"
        ]
        response = await self._client.aio.models.generate_content(
            model=self._model,
            contents=contents,
            config=types.GenerateContentConfig(
                temperature=temperature,
                system_instruction=system,
            ),
        )
        return response.text or ""
