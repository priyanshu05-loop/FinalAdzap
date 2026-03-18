import os
import json
import re
import time
import logging
from dotenv import load_dotenv

import google.generativeai as genai

load_dotenv()

logger = logging.getLogger(__name__)

_configured = False


def _ensure_configured():
    global _configured
    if not _configured:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not set in .env")
        genai.configure(api_key=api_key)
        _configured = True


def _is_rate_limit_error(e: Exception) -> bool:
    return "429" in str(e) or "quota" in str(e).lower() or "rate" in str(e).lower()


# ─── Ad Copy Generation ───────────────────────────────────────────────────────
def generate_ad_copy(prompt: str) -> dict:
    """
    Generate ad copy using Gemini. Tries multiple models with retry on rate limit.
    Returns { headline, description, cta }
    """
    _ensure_configured()

    system_prompt = (
        "You are an expert marketing copywriter. "
        "Given the context below, generate a compelling advertisement.\n"
        "Rules:\n"
        "- headline: short, punchy, product-specific, max 8 words\n"
        "- description: 1-2 benefit-focused sentences about this specific product, max 25 words\n"
        "- cta: 2-4 words (e.g. 'Shop Now', 'Buy Today', 'Discover More')\n\n"
        "Respond ONLY with raw JSON (no markdown, no code fences):\n"
        '{"headline": "...", "description": "...", "cta": "..."}'
    )

    full_prompt = f"{system_prompt}\n\nContext: {prompt}"

    # Try models in order — fallback to lighter models if rate limited
    copy_models = [
        "gemini-2.0-flash",
        "gemini-2.0-flash-lite",
        "gemini-2.5-flash",
    ]

    for model_name in copy_models:
        for attempt in range(2):  # retry once on rate limit
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(full_prompt)
                text = response.text.strip()

                # Strip markdown code fences
                text = re.sub(r"^```[a-z]*\n?", "", text).rstrip("` \n").strip()

                json_match = re.search(r"\{.*\}", text, re.DOTALL)
                if json_match:
                    data = json.loads(json_match.group())
                    headline    = data.get("headline", "").strip()
                    description = data.get("description", "").strip()
                    cta         = data.get("cta", "").strip()

                    if headline and description and cta:
                        logger.info(f"✅ Ad copy via {model_name}: '{headline}'")
                        return {"headline": headline, "description": description, "cta": cta}

                logger.warning(f"JSON parse failed from {model_name}. Raw: {text[:200]}")
                break  # Don't retry on parse failure, try next model

            except Exception as e:
                if _is_rate_limit_error(e) and attempt == 0:
                    logger.warning(f"{model_name} rate limited. Waiting 5s before retry...")
                    time.sleep(5)
                    continue
                logger.warning(f"{model_name} failed: {type(e).__name__}: {e}")
                break  # Try next model

    logger.error("All copy models failed — returning fallback copy")
    return {
        "headline":    "Elegance That Speaks for Itself",
        "description": "Experience timeless quality crafted to elevate every moment.",
        "cta":         "Shop Now",
    }


# ─── Image Generation ─────────────────────────────────────────────────────────
def generate_ad_image(ad_prompt: str) -> bytes | None:
    """
    Generate advertisement poster image. Tries multiple Gemini image models.
    Returns image bytes or None (Pillow fallback in route handler).
    """
    _ensure_configured()

    image_prompt = (
        f"Professional advertisement poster for: {ad_prompt}. "
        "High quality, vibrant colors, elegant premium aesthetic, "
        "cinematic lighting, modern design, photorealistic. No watermarks, no text overlays."
    )

    # Image generation models to try in order
    image_models = [
        "gemini-2.5-flash-image",
        "gemini-3.1-flash-image-preview",
        "gemini-2.5-flash",           # may support image output
    ]

    for model_name in image_models:
        try:
            logger.info(f"Trying image generation with {model_name}...")
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(
                contents=image_prompt,
                generation_config={"response_modalities": ["IMAGE"]},
            )
            for part in response.candidates[0].content.parts:
                if hasattr(part, "inline_data") and part.inline_data:
                    mime = getattr(part.inline_data, "mime_type", "")
                    if "image" in mime:
                        logger.info(f"✅ Image generated via {model_name}")
                        return part.inline_data.data

            logger.warning(f"{model_name}: no image parts in response.")

        except Exception as e:
            if _is_rate_limit_error(e):
                logger.warning(f"{model_name} rate limited — trying next model.")
                time.sleep(2)
            else:
                logger.warning(f"{model_name} failed: {type(e).__name__}: {e}")

    # Final attempt: Imagen via new google-genai SDK
    try:
        logger.info("Attempting Imagen 3 via google-genai SDK...")
        from google import genai as new_genai
        from google.genai import types as new_types

        client = new_genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = client.models.generate_images(
            model="imagen-3.0-fast-generate-001",
            prompt=image_prompt,
            config=new_types.GenerateImagesConfig(
                number_of_images=1,
                aspect_ratio="1:1",
            ),
        )
        if response.generated_images:
            logger.info("✅ Image generated via Imagen 3 Fast")
            return response.generated_images[0].image.image_bytes

    except Exception as e:
        logger.warning(f"Imagen 3 SDK failed: {type(e).__name__}: {e}")

    logger.warning("All image generation attempts failed — Pillow fallback will be used.")
    return None
