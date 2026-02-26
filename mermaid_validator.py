import re


class MermaidValidationError(ValueError):
    pass


def validate_mermaid(text: str) -> str:
    cleaned = text.strip()

    # Remove fenced markdown if model returns ```mermaid ... ```.
    cleaned = re.sub(r"^```(?:mermaid)?\\s*", "", cleaned)
    cleaned = re.sub(r"\\s*```$", "", cleaned)

    match = re.search(r"flowchart\s+(TD|LR)\b", cleaned, flags=re.IGNORECASE)
    if not match:
        raise MermaidValidationError("Invalid Mermaid output: missing 'flowchart TD' or 'flowchart LR'")

    cleaned = cleaned[match.start() :].strip()
    cleaned = _normalize_common_mermaid_issues(cleaned)

    if len(cleaned.splitlines()) < 2:
        raise MermaidValidationError("Invalid Mermaid output: not enough nodes/edges")

    return cleaned


def _normalize_common_mermaid_issues(text: str) -> str:
    # Groq/LLM outputs sometimes include smart punctuation or malformed edge-label arrow tails.
    text = (
        text.replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u2192", "-->")
    )
    # Fix invalid `|label|> B` into `|label| B`.
    text = re.sub(r"\|>\s*([A-Za-z0-9_])", r"| \1", text)
    # Normalize graph header direction token casing.
    text = re.sub(r"^flowchart\s+td\b", "flowchart TD", text, flags=re.IGNORECASE)
    text = re.sub(r"^flowchart\s+lr\b", "flowchart LR", text, flags=re.IGNORECASE)
    return text.strip()
