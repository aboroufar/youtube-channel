"""Gemini as the text LLM (JSON answers). Used while no Anthropic key is configured."""
import json
import os

import httpx


class GeminiLLM:
    def __init__(self):
        self.key = os.environ["GEMINI_API_KEY"]
        self.model = os.environ.get("GEMINI_TEXT_MODEL", "gemini-pro-latest")

    def complete(self, prompt: str, schema: dict | None = None) -> dict:
        r = httpx.post(f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent",
                       headers={"x-goog-api-key": self.key}, timeout=300,
                       json={"contents": [{"parts": [{"text": prompt}]}],
                             "generationConfig": {"responseMimeType": "application/json", "temperature": 0.4}})
        if r.status_code != 200:
            raise RuntimeError(f"Gemini {r.status_code}: {r.text[:300]}")
        return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
