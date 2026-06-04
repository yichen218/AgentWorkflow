import json
import re
from typing import Any, Dict, Optional

from app.config import get_settings


class LLMService:
    """OpenAI-compatible LLM wrapper with safe JSON parsing and offline fallback support."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self._client = None
        if self.settings.openai_api_key:
            try:
                from openai import OpenAI

                self._client = OpenAI(api_key=self.settings.openai_api_key, base_url=self.settings.openai_base_url)
            except Exception:
                self._client = None

    @property
    def available(self) -> bool:
        return self._client is not None

    def complete(self, prompt: str, temperature: float = 0.2) -> Optional[str]:
        if not self._client:
            return None
        try:
            response = self._client.chat.completions.create(
                model=self.settings.openai_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
            )
            return response.choices[0].message.content or ""
        except Exception:
            return None

    def complete_json(self, prompt: str, fallback: Dict[str, Any]) -> Dict[str, Any]:
        content = self.complete(prompt)
        if not content:
            return fallback
        parsed = parse_json_object(content)
        return parsed if parsed is not None else fallback


def parse_json_object(content: str) -> Optional[Dict[str, Any]]:
    """Parse a JSON object from raw model output, including fenced code blocks."""
    try:
        data = json.loads(content)
        return data if isinstance(data, dict) else None
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", content, flags=re.DOTALL)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
        return data if isinstance(data, dict) else None
    except json.JSONDecodeError:
        return None
