from typing import Optional

import requests

from config import (
    GROQ_API_KEY,
    GROQ_BASE_URL,
    DEFAULT_MODEL,
    REQUEST_TIMEOUT_SECONDS,
)


class LLMProviderError(RuntimeError):
    pass


def call_llm(
    prompt: str,
    model: Optional[str] = None,
    temperature: float = 0.4,
    max_tokens: int = 1200,
    system_message: str = "You generate only Mermaid flowchart syntax. No explanations.",
) -> str:
    if not GROQ_API_KEY:
        raise LLMProviderError("GROQ_API_KEY is missing. Set it in .env.")

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }

    body = {
        "model": model or DEFAULT_MODEL,
        "messages": [
            {"role": "system", "content": system_message},
            {"role": "user", "content": prompt},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    response = requests.post(
        GROQ_BASE_URL,
        headers=headers,
        json=body,
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    try:
        response.raise_for_status()
    except requests.HTTPError as exc:
        raise LLMProviderError(f"Groq request failed: {response.text}") from exc

    data = response.json()
    choices = data.get("choices")
    if not choices:
        raise LLMProviderError(f"Unexpected Groq response: {data}")

    content = choices[0].get("message", {}).get("content", "")
    if not content:
        raise LLMProviderError("Groq returned empty content")

    return content
