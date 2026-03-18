from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.models.schemas import AdResponse
from app.services.detection import detect_objects
from app.services.captioning import generate_caption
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

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/jpg"}


@router.post("/detect", response_model=AdResponse)
async def detect_and_generate(
    file: UploadFile = File(...),
    platform: str = Form("instagram"),
):
    """Image → Advertisement: YOLO detection → BLIP caption → Gemini copy → Stability AI image."""
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Unsupported image type.")

    try:
        image_bytes = await file.read()
        logger.info(f"Received image: {file.filename}, size: {len(image_bytes)} bytes")

        # Step 1: YOLO object detection
        objects = detect_objects(image_bytes)
        logger.info(f"Detected objects: {objects}")

        # Step 2: BLIP image captioning
        caption = generate_caption(image_bytes)
        logger.info(f"Caption: {caption}")

        # Step 3: Build context prompt
        objects_str = ", ".join(objects) if objects else "product"
        context_prompt = (
            f"Objects detected in image: {objects_str}. "
            f"Scene description: {caption}. "
            f"Generate a compelling advertisement for this product/scene."
        )

        # Step 4: Generate ad copy via Gemini
        ad_copy = generate_ad_copy(context_prompt)

        # Step 5: Build image prompt from caption + headline
        image_prompt = f"{caption} — {ad_copy['headline']}, advertisement poster"

        # Step 6: Try Stability AI first (best quality)
        gen_image_bytes = generate_image_stability(image_prompt)

        # Step 7: Fallback to Gemini image generation
        if not gen_image_bytes:
            logger.info("Stability AI failed — trying Gemini image generation.")
            gen_image_bytes = generate_ad_image(image_prompt)

        # Step 8: Final fallback to Pillow ad card
        if not gen_image_bytes:
            logger.info("All AI image gen failed — using Pillow ad card.")
            gen_image_bytes = create_ad_card(
                headline=ad_copy["headline"],
                description=ad_copy["description"],
                cta=ad_copy["cta"],
            )

        # Step 9: Save generated ad image
        filename = f"{uuid.uuid4().hex}.png"
        filepath = os.path.join(OUTPUT_DIR, filename)
        with open(filepath, "wb") as f:
            f.write(gen_image_bytes)

        image_url = f"/output/{filename}"

        return AdResponse(
            headline=ad_copy["headline"],
            description=ad_copy["description"],
            cta=ad_copy["cta"],
            image_url=image_url,
            platform=platform,
        )

    except Exception as e:
        logger.error(f"Detect endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
