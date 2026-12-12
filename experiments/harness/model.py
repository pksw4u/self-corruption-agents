"""OpenAI-compatible LLM client (works with subq savant 1.4).

Endpoint: https://api.subq.ai/v1  model: subq-savant-1.4
API key read from the SUBQ_API_KEY environment variable at runtime.
"""

from __future__ import annotations

import os
import time
from typing import Any

from openai import OpenAI


class ModelClient:
    def __init__(
        self,
        *,
        model: str = "subq-savant-1.4",
        base_url: str = "https://api.subq.ai/v1",
        api_key: str | None = None,
        temperature: float = 1.0,  # subq savant 1.4 requires 1.0
        max_tokens: int = 1024,
        retries: int = 3,
    ) -> None:
        key = api_key or os.environ.get("SUBQ_API_KEY")
        if not key:
            raise RuntimeError("SUBQ_API_KEY is not set (set it or pass api_key=)")
        self.client = OpenAI(api_key=key, base_url=base_url)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.retries = retries

    def chat(self, messages: list[dict[str, str]]) -> str:
        """Single completion. Text-only protocol for the harness tools."""
        last = None
        for attempt in range(self.retries):
            try:
                resp = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=self.temperature,
                    max_tokens=self.max_tokens,
                )
                return resp.choices[0].message.content or ""
            except Exception as exc:  # transient failures: back off and retry
                last = exc
                time.sleep(2 ** attempt)
        raise RuntimeError(f"model call failed after {self.retries} retries: {last}")
