"""
Stability AI image generation service.
Uses the Stability AI REST API v2beta (Stable Image Core).
Docs: https://platform.stability.ai/docs/api-reference
"""

import os
import logging
import httpx
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

STABILITY_API_URL = "https://api.stability.ai/v2beta/stable-image/generate/core"


def generate_image_stability(prompt: str) -> bytes | None:
    """
    Generate an advertisement image using Stability AI Stable Image Core.

    Args:
        prompt: Description of the image to generate
    Returns:
        PNG image bytes, or None on failure
    """
    api_key = os.getenv("STABILITY_API_KEY")
    if not api_key:
        logger.warning("STABILITY_API_KEY not set — skipping Stability AI")
        return None

    full_prompt = (
        f"Professional advertisement poster for: {prompt}. "
        "High quality product photography, vibrant gradient background, "
        "premium brand aesthetic, cinematic lighting, elegant modern design, "
        "4K ultra detailed, sharp focus. No watermarks, no text overlays."
    )

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "image/*",
    }

    # Stability AI v2beta requires multipart/form-data — use files= in httpx
    files = {
        "prompt":        (None, full_prompt),
        "output_format": (None, "png"),
        "aspect_ratio":  (None, "1:1"),
    }

    try:
        logger.info("Calling Stability AI Stable Image Core API...")
        with httpx.Client(timeout=60.0) as client:
            response = client.post(
                STABILITY_API_URL,
                headers=headers,
                files=files,
            )

        if response.status_code == 200:
            logger.info(f"✅ Stability AI image generated! Size: {len(response.content)} bytes")
            return response.content

        else:
            logger.error(
                f"Stability AI API error {response.status_code}: {response.text[:300]}"
            )
            return None

    except Exception as e:
        logger.error(f"Stability AI request failed: {type(e).__name__}: {e}")
        return None
