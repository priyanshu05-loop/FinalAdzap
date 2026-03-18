from fastapi import APIRouter, HTTPException
from app.models.schemas import TextAdRequest, AdResponse
from app.services.gemini import generate_ad_copy, generate_ad_image
from app.services.stability_ai import generate_image_stability
from app.services.image_gen import create_ad_card
import uuid
import os
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)


@router.post("/generate", response_model=AdResponse)
async def generate_ad(request: TextAdRequest):
    """Text → Advertisement: takes a user description, returns ad copy + image."""
    try:
        logger.info(f"Generating ad for prompt: {request.prompt}")

        # Step 1: Generate ad copy via Gemini
        ad_copy = generate_ad_copy(request.prompt)

        # Step 2: Build a rich image prompt
        image_prompt = f"{request.prompt} — {ad_copy['headline']}"

        # Step 3: Try Stability AI first (best quality)
        image_bytes = generate_image_stability(image_prompt)

        # Step 4: Fallback to Gemini image generation
        if not image_bytes:
            logger.info("Stability AI failed — trying Gemini image generation.")
            image_bytes = generate_ad_image(image_prompt)

        # Step 5: Final fallback to Pillow ad card
        if not image_bytes:
            logger.info("All AI image gen failed — using Pillow ad card.")
            image_bytes = create_ad_card(
                headline=ad_copy["headline"],
                description=ad_copy["description"],
                cta=ad_copy["cta"],
            )

        # Step 6: Save image
        filename = f"{uuid.uuid4().hex}.png"
        filepath = os.path.join(OUTPUT_DIR, filename)
        with open(filepath, "wb") as f:
            f.write(image_bytes)

        image_url = f"/output/{filename}"

        return AdResponse(
            headline=ad_copy["headline"],
            description=ad_copy["description"],
            cta=ad_copy["cta"],
            image_url=image_url,
            platform=request.platform,
        )

    except Exception as e:
        logger.error(f"Generate endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
