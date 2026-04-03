import json
import logging
import os
import random
import re
import time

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


def _is_rate_limit_error(exc: Exception) -> bool:
    text = str(exc).lower()
    return "429" in text or "quota" in text or "rate" in text


def infer_ad_intent(prompt: str, platform: str = "instagram") -> dict:
    text = f"{prompt} {platform}".lower()

    resale_keywords = {
        "sell", "selling", "resale", "second hand", "used", "olx", "bike", "car",
        "scooter", "furniture", "chair", "table", "sofa", "owner", "price", "cash",
    }
    local_shop_keywords = {
        "shop", "store", "bakery", "cake", "pastry", "dessert", "cafe", "restaurant",
        "fresh", "custom cake", "birthday cake", "sweet", "flavour", "visit", "order",
    }

    if platform.lower() == "olx" or any(keyword in text for keyword in resale_keywords):
        return {
            "intent": "resale_listing",
            "tone": "trustworthy, specific, realistic",
            "copy_style": "Write like a strong classified listing ad focused on condition, value, and easy contact.",
            "cta_examples": ["Message Seller", "Call Now", "Check Price", "Book Viewing"],
        }

    if any(keyword in text for keyword in local_shop_keywords):
        return {
            "intent": "local_shop_promo",
            "tone": "friendly, appetizing, inviting",
            "copy_style": "Write like a local business promotion focused on taste, freshness, occasions, and nearby footfall.",
            "cta_examples": ["Order Today", "Visit Today", "Book Now", "Taste Now"],
        }

    return {
        "intent": "brand_campaign",
        "tone": "confident, product-focused, campaign-ready",
        "copy_style": "Write like a modern ad campaign with a clear benefit, sharp hook, and conversion-first wording.",
        "cta_examples": ["Shop Now", "Discover More", "Try It Now", "Learn More"],
    }


def _fallback_copy(prompt: str, platform: str = "instagram") -> dict:
    intent = infer_ad_intent(prompt, platform)
    compressed = re.sub(r"\s+", " ", prompt).strip()
    short_subject = compressed[:28] if compressed else "Your Product"

    if intent["intent"] == "resale_listing":
        return random.choice(
            [
                {
                    "headline": f"{short_subject} For Sale",
                    "description": "Well-kept item with clear value and ready for a quick deal. Perfect for buyers who want something solid without overspending.",
                    "cta": "Message Seller",
                },
                {
                    "headline": "Ready To Ride, Ready To Buy",
                    "description": "A practical resale option with strong value, usable condition, and easy seller contact for fast decisions.",
                    "cta": "Check Price",
                },
            ]
        )

    if intent["intent"] == "local_shop_promo":
        return random.choice(
            [
                {
                    "headline": "Fresh Bakes, Happy Moments",
                    "description": "Bring customers in with fresh flavour, celebration-ready options, and a local experience people want to repeat.",
                    "cta": "Order Today",
                },
                {
                    "headline": "Taste Worth Coming Back For",
                    "description": "Perfect for birthdays, quick cravings, and everyday sweet moments made fresh in your shop.",
                    "cta": "Visit Today",
                },
            ]
        )

    return random.choice(
        [
            {
                "headline": "Built To Grab Attention",
                "description": "A sharper message and stronger product focus to turn interest into real action.",
                "cta": "Shop Now",
            },
            {
                "headline": "Make Every Scroll Count",
                "description": "Clear value, strong visual energy, and a product story that feels campaign-ready.",
                "cta": "Discover More",
            },
        ]
    )


def generate_ad_copy(prompt: str, platform: str = "instagram") -> dict:
    _ensure_configured()
    intent = infer_ad_intent(prompt, platform)

    system_prompt = (
        "You are an expert advertising copywriter who must avoid repetitive generic ad copy. "
        "Change your writing style based on the product and user goal.\n"
        f"Primary intent: {intent['intent']}\n"
        f"Tone: {intent['tone']}\n"
        f"Style guidance: {intent['copy_style']}\n"
        f"Useful CTA examples: {', '.join(intent['cta_examples'])}\n"
        "Rules:\n"
        "- headline: max 9 words, specific, product-aware, not generic\n"
        "- description: max 28 words, concrete and believable\n"
        "- cta: 2-4 words matching the intent\n"
        "- for resale ads, sound like a classified listing or OLX-ready sales ad\n"
        "- for local shops like cake or bakery ads, mention freshness, taste, custom orders, or occasions when relevant\n"
        "- for brand campaigns, keep it polished and benefit-led\n"
        "- do not output the same pattern every time\n"
        "- avoid vague lines like 'Elegance That Speaks For Itself' unless clearly relevant\n\n"
        "Respond only with raw JSON:\n"
        '{"headline":"...","description":"...","cta":"..."}'
    )

    full_prompt = f"{system_prompt}\n\nPlatform: {platform}\nContext: {prompt}"
    models = ["gemini-2.0-flash", "gemini-2.0-flash-lite", "gemini-2.5-flash"]

    for model_name in models:
        for attempt in range(2):
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(full_prompt)
                text = response.text.strip()
                text = re.sub(r"^```[a-z]*\n?", "", text).rstrip("` \n").strip()
                match = re.search(r"\{.*\}", text, re.DOTALL)
                if not match:
                    logger.warning("JSON parse failed from %s. Raw: %s", model_name, text[:200])
                    break

                data = json.loads(match.group())
                headline = data.get("headline", "").strip()
                description = data.get("description", "").strip()
                cta = data.get("cta", "").strip()
                if headline and description and cta:
                    logger.info("Ad copy via %s: %s", model_name, headline)
                    return {"headline": headline, "description": description, "cta": cta}
                break
            except Exception as exc:
                if _is_rate_limit_error(exc) and attempt == 0:
                    logger.warning("%s rate limited. Waiting 5s before retry...", model_name)
                    time.sleep(5)
                    continue
                logger.warning("%s failed: %s: %s", model_name, type(exc).__name__, exc)
                break

    logger.error("All copy models failed, returning fallback copy.")
    return _fallback_copy(prompt, platform)


_MASTER_TEMPLATE = (
    "Create a high-end commercial advertisement poster for {user_prompt}. "
    "Style: ultra realistic, cinematic lighting, premium aesthetic, modern marketing design, "
    "editorial ad direction with clear product hierarchy. "
    "Composition: product centered, clean background, strong focus, safe space for overlay text. "
    "Lighting: dramatic yet believable, polished commercial photography. "
    "Details: crisp textures, rich color contrast, no watermarks, no random logo blocks, no fake website text."
)


def build_ad_image_prompt(user_prompt: str) -> str:
    return _MASTER_TEMPLATE.format(user_prompt=user_prompt)


def enhance_prompt_with_gemini(user_prompt: str) -> str:
    _ensure_configured()

    system_instruction = (
        "You are an expert prompt engineer for product advertisements. "
        "Generate one detailed image prompt based on the actual product category and user goal.\n"
        "Rules:\n"
        "- infer if the ad is a resale listing, local shop promo, or brand campaign\n"
        "- if resale/listing, keep the product realistic and clearly visible like a clean marketplace hero image\n"
        "- if bakery/food, include appetizing texture, freshness, and shop-promo energy\n"
        "- if electronics/fashion/beauty, use category-specific commercial details\n"
        "- avoid random human subjects unless the input clearly requests them\n"
        "- avoid placeholder logo boxes, fake websites, and overdesigned poster clutter\n"
        "- output only the prompt text, one paragraph, max 130 words"
    )

    full_prompt = f"{system_instruction}\n\nUser input: {user_prompt}"
    for attempt in range(3):
        try:
            model = genai.GenerativeModel("gemini-2.0-flash")
            response = model.generate_content(full_prompt)
            enhanced = response.text.strip()
            if enhanced and len(enhanced) > 40:
                logger.info("Enhanced image prompt generated (%s chars)", len(enhanced))
                return enhanced
        except Exception as exc:
            if _is_rate_limit_error(exc) and attempt < 2:
                logger.warning("Prompt enhancement rate limited, waiting 3s...")
                time.sleep(3)
                continue
            logger.warning("Gemini enhance failed: %s: %s", type(exc).__name__, exc)
            break

    logger.info("Falling back to static image prompt template.")
    return build_ad_image_prompt(user_prompt)


def generate_ad_image(ad_prompt: str) -> bytes | None:
    _ensure_configured()
    image_models = [
        "gemini-2.5-flash-image",
        "gemini-3.1-flash-image-preview",
        "gemini-2.5-flash",
    ]

    for model_name in image_models:
        try:
            logger.info("Trying image generation with %s...", model_name)
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(
                contents=ad_prompt,
                generation_config={"response_modalities": ["IMAGE"]},
            )
            for part in response.candidates[0].content.parts:
                if hasattr(part, "inline_data") and part.inline_data:
                    mime_type = getattr(part.inline_data, "mime_type", "")
                    if "image" in mime_type:
                        logger.info("Image generated via %s", model_name)
                        return part.inline_data.data
            logger.warning("%s returned no image parts.", model_name)
        except Exception as exc:
            if _is_rate_limit_error(exc):
                logger.warning("%s rate limited, trying next model.", model_name)
                time.sleep(2)
            else:
                logger.warning("%s failed: %s: %s", model_name, type(exc).__name__, exc)

    try:
        logger.info("Attempting Imagen 3 via google-genai SDK...")
        from google import genai as new_genai
        from google.genai import types as new_types

        client = new_genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = client.models.generate_images(
            model="imagen-3.0-fast-generate-001",
            prompt=ad_prompt,
            config=new_types.GenerateImagesConfig(number_of_images=1, aspect_ratio="1:1"),
        )
        if response.generated_images:
            logger.info("Image generated via Imagen 3 Fast")
            return response.generated_images[0].image.image_bytes
    except Exception as exc:
        logger.warning("Imagen 3 SDK failed: %s: %s", type(exc).__name__, exc)

    logger.warning("All image generation attempts failed, Pillow fallback will be used.")
    return None
