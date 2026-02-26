import base64
import os
import uuid

import requests

from config import MERMAID_INK_BASE_URL, MERMAID_INK_TIMEOUT_SECONDS, ROADMAPS_DIR


class MermaidRenderError(RuntimeError):
    pass


def encode_mermaid(mermaid_text: str) -> str:
    encoded_bytes = base64.urlsafe_b64encode(mermaid_text.encode("utf-8"))
    return encoded_bytes.decode("utf-8")


def render_mermaid_to_image(mermaid_text: str, output_dir: str = ROADMAPS_DIR) -> str:
    os.makedirs(output_dir, exist_ok=True)

    encoded = encode_mermaid(mermaid_text)
    base = MERMAID_INK_BASE_URL.rstrip("/") + "/"
    image_url = f"{base}{encoded}"

    try:
        response = requests.get(image_url, timeout=MERMAID_INK_TIMEOUT_SECONDS)
    except requests.RequestException as exc:
        raise MermaidRenderError(f"Mermaid Ink request failed: {exc}") from exc

    if response.status_code != 200:
        raise MermaidRenderError(
            f"Mermaid Ink render failed with status {response.status_code}: {response.text[:300]}"
        )

    content_type = response.headers.get("Content-Type", "")
    if not content_type.startswith("image/"):
        raise MermaidRenderError(
            f"Mermaid Ink returned non-image content type: {content_type or 'unknown'}"
        )

    filename = f"{uuid.uuid4()}.png"
    filepath = os.path.join(output_dir, filename)
    with open(filepath, "wb") as file:
        file.write(response.content)

    return filepath
