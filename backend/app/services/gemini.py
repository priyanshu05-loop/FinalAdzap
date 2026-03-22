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


# ─── Master Prompt Templates (Tier 1 — Static) ──────────────────────────────
_MASTER_TEMPLATE = (
    "Create a high-end commercial advertisement poster for {user_prompt}. "
    "Style: ultra realistic, cinematic lighting, premium aesthetic, modern marketing design, "
    "trending Behance and Dribbble editorial ad style. "
    "Composition: product centered, clean minimal background, shallow depth of field, "
    "bokeh background, brand logo placement zone, bold typography space. "
    "Lighting: dramatic shadows, soft glow, professional studio lighting, "
    "rim lighting, lens flare effect. "
    "Details: hyper detailed, glossy reflections, vibrant saturated colors, "
    "sharp focus, micro textures visible. "
    "Mood: luxury, trendy, eye-catching, emotionally engaging advertisement. "
    "Quality: 8K resolution, professional commercial photography, "
    "advertising poster, print-ready. "
    "No watermarks. No text overlaid on product. No people unless specified."
)


def build_ad_image_prompt(user_prompt: str) -> str:
    """
    Tier 1: Wraps any simple user prompt into a rich cinematic master template.
    Always fast — no extra API call required.
    """
    return _MASTER_TEMPLATE.format(user_prompt=user_prompt)


# ─── AI-Powered Prompt Enhancer (Tier 2 — Gemini Text) ───────────────────────
def enhance_prompt_with_gemini(user_prompt: str) -> str:
    """
    Tier 2: Uses Gemini text model to generate a product-category-aware,
    hyper-specific cinematic image prompt from the user's simple input.
    
    Falls back to Tier 1 (build_ad_image_prompt) if rate-limited or on error.
    """
    _ensure_configured()

    system_instruction = (
        "You are an expert AI prompt engineer specializing in commercial advertisement photography prompts. "
        "Your job is to take a simple product description and output ONE single ultra-detailed image generation prompt "
        "that will produce a cinematic, premium, Behance/Dribbble quality advertisement poster.\n\n"
        "RULES:\n"
        "- Identify the product category (shoes, food, beverage, electronics, fashion, cosmetics, etc.)\n"
        "- Add product-specific visual details (e.g. shoes → leather texture, swoosh motion blur, hovering above fog; "
        "beverage → macro water droplets, ice condensation, splash, backlit liquid glow; "
        "food → steam wisps, macro texture, vivid food colors, rustic/modern plating; "
        "cosmetics → glass reflection, pastel gradients, dewy skin texture, floral elements; "
        "electronics → carbon fiber, circuit-glow, futuristic neon, floating product)\n"
        "- Always include: cinematic lighting, dramatic shadows, vibrant colors, 8K quality, "
        "Behance editorial ad style, brand logo placement zone, minimal text area, no watermarks\n"
        "- Output ONLY the raw image prompt text. No explanations, no labels, no markdown. "
        "Single paragraph. Max 120 words."
    )

    full_prompt = f"{system_instruction}\n\nUser input: {user_prompt}"

    for attempt in range(3):
        try:
            model = genai.GenerativeModel("gemini-2.0-flash")
            response = model.generate_content(full_prompt)
            enhanced = response.text.strip()
            if enhanced and len(enhanced) > 50:
                logger.info(f"[PROMPT ENHANCE] ✨ AI-enhanced prompt generated ({len(enhanced)} chars)")
                return enhanced
        except Exception as e:
            if _is_rate_limit_error(e) and attempt < 2:
                logger.warning(f"[PROMPT ENHANCE] Rate limited (attempt {attempt+1}) — waiting 3s...")
                time.sleep(3)
                continue
            logger.warning(f"[PROMPT ENHANCE] Gemini enhance failed: {type(e).__name__}: {e}")
            break

    # Graceful fallback to Tier 1 static template
    logger.info("[PROMPT ENHANCE] Falling back to static master template (Tier 1)")
    return build_ad_image_prompt(user_prompt)


# ─── Image Generation ─────────────────────────────────────────────────────────
def generate_ad_image(ad_prompt: str) -> bytes | None:
    """
    Generate advertisement poster image. Tries multiple Gemini image models.
    The ad_prompt here should already be enhanced by enhance_prompt_with_gemini().
    Returns image bytes or None (Pillow fallback in route handler).
    """
    _ensure_configured()

    # ad_prompt is already enhanced upstream; no extra wrapping needed
    image_prompt = ad_prompt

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
