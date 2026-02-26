import base64
import os
import uuid
from urllib.parse import quote_plus

import requests

from config import (
    MERMAID_BG_COLOR,
    MERMAID_INK_BASE_URL,
    MERMAID_INK_TIMEOUT_SECONDS,
    MERMAID_OUTPUT_FORMAT,
    ROADMAPS_DIR,
)


class MermaidRenderError(RuntimeError):
    pass


def encode_mermaid(mermaid_text: str) -> str:
    encoded_bytes = base64.urlsafe_b64encode(mermaid_text.encode("utf-8"))
    return encoded_bytes.decode("utf-8")


def render_mermaid_to_image(mermaid_text: str, output_dir: str = ROADMAPS_DIR) -> str:
    os.makedirs(output_dir, exist_ok=True)

    encoded = encode_mermaid(mermaid_text)
    base = _normalized_base_url(MERMAID_INK_BASE_URL, MERMAID_OUTPUT_FORMAT)
    image_url = f"{base}{encoded}?bgColor={quote_plus(MERMAID_BG_COLOR)}"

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

    extension = _extension_from_content_type(content_type, MERMAID_OUTPUT_FORMAT)
    filename = f"{uuid.uuid4()}.{extension}"
    filepath = os.path.join(output_dir, filename)
    with open(filepath, "wb") as file:
        file.write(response.content)

    return filepath


def _normalized_base_url(base_url: str, output_format: str) -> str:
    base = base_url.rstrip("/")
    fmt = "svg" if output_format == "svg" else "img"
    if base.endswith("/svg"):
        return base[:-4] + f"/{fmt}/"
    if base.endswith("/img"):
        return base[:-4] + f"/{fmt}/"
    if base.endswith("/svg/"):
        return base[:-5] + f"/{fmt}/"
    if base.endswith("/img/"):
        return base[:-5] + f"/{fmt}/"
    return f"{base}/{fmt}/"


def _extension_from_content_type(content_type: str, requested_format: str) -> str:
    if "svg" in content_type:
        return "svg"
    if "png" in content_type:
        return "png"
    return "svg" if requested_format == "svg" else "png"
