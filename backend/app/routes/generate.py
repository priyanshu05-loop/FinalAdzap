from fastapi import APIRouter, HTTPException
from app.models.schemas import TextAdRequest, AdResponse
from app.services.gemini import generate_ad_copy, generate_ad_image, enhance_prompt_with_gemini
from app.services.stability_ai import generate_image_stability
from app.services.image_gen import create_ad_card, compose_ad_poster
from app.services.detection import detect_subject_bbox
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

        # Step 2: AI-enhance the user's prompt into a cinematic image prompt
        logger.info("[PROMPT ENHANCE] Enhancing prompt for image generation...")
        enhanced_image_prompt = enhance_prompt_with_gemini(
            f"{request.prompt} — {ad_copy['headline']}"
        )
        logger.info(f"[PROMPT ENHANCE] Final prompt preview: {enhanced_image_prompt[:120]}...")

        # Step 3: Try Stability AI first (best quality) with enhanced prompt
        image_bytes = generate_image_stability(enhanced_image_prompt)

        # Step 4: Fallback to Gemini image generation with enhanced prompt
        if not image_bytes:
            logger.info("Stability AI failed — trying Gemini image generation.")
            image_bytes = generate_ad_image(enhanced_image_prompt)

        # Step 5: Final fallback to Pillow ad card (already includes text overlay)
        if not image_bytes:
            logger.info("All AI image gen failed — using Pillow ad card.")
            image_bytes = create_ad_card(
                headline=ad_copy["headline"],
                description=ad_copy["description"],
                cta=ad_copy["cta"],
            )
        else:
            # Step 5a: Run YOLO to find product bounding box (non-blocking — falls back to None)
            logger.info("[YOLO] Detecting subject bounding box for dynamic text placement...")
            subject_bbox = detect_subject_bbox(image_bytes)
            if subject_bbox:
                logger.info(f"[YOLO] Subject bbox: {subject_bbox}")
            else:
                logger.info("[YOLO] No subject detected — using pure brightness analysis.")

            # Step 5b: Composite ad copy text onto the AI-generated image,
            #          keeping text OUT of the detected subject zone.
            logger.info("[COMPOSE] Overlaying ad copy with dynamic placement...")
            image_bytes = compose_ad_poster(
                image_bytes=image_bytes,
                headline=ad_copy["headline"],
                description=ad_copy["description"],
                cta=ad_copy["cta"],
                company_email=request.company_email,
                company_phone=request.company_phone,
                subject_bbox=subject_bbox,
            )
            logger.info("[COMPOSE] ✅ Ad copy composited dynamically")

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


