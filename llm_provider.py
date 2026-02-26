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


DEFAULT_SYSTEM_MESSAGE = """
You are a strict Mermaid diagram generator.

You must:
- Generate valid Mermaid flowchart syntax.
- Use only supported Mermaid constructs.
- Use ONLY --> for arrows.
- Never invent custom arrow styles.
- Never output markdown.
- Never output explanations.
- Never output HTML.

Your output must be directly renderable without modification.
""".strip()


def call_llm(
    prompt: str,
    model: Optional[str] = None,
    temperature: float = 0.2,
    max_tokens: int = 1200,
    system_message: str = DEFAULT_SYSTEM_MESSAGE,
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
