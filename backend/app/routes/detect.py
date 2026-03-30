from fastapi import APIRouter, File, Form, HTTPException, UploadFile
import logging
import os
import uuid

from app.models.schemas import AdResponse
from app.services.captioning import generate_caption
from app.services.detection import detect_objects, detect_subject_bbox
from app.services.gemini import generate_ad_copy
from app.services.image_gen import compose_ad_poster, create_ad_card
from app.services.prompt_rl import prompt_optimizer, reward_model

router = APIRouter()
logger = logging.getLogger(__name__)

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/jpg"}


@router.post("/detect", response_model=AdResponse)
async def detect_and_generate(
    file: UploadFile = File(...),
    platform: str = Form("instagram"),
    company_email: str | None = Form(None),
    company_phone: str | None = Form(None),
    company_address: str | None = Form(None),
    company_website: str | None = Form(None),
):
    """Image to advertisement with feedback-driven prompt optimization."""
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Unsupported image type.")

    try:
        image_bytes = await file.read()
        logger.info("Received image: %s, size: %s bytes", file.filename, len(image_bytes))

        objects = detect_objects(image_bytes)
        caption = generate_caption(image_bytes)

        objects_str = ", ".join(objects) if objects else "product"
        context_prompt = (
            f"Objects detected in image: {objects_str}. "
            f"Scene description: {caption}. "
            f"Generate a compelling advertisement for this product or scene."
        )

        optimized = prompt_optimizer.optimize_prompt(context_prompt, mode="image")
        prompt_for_generation = optimized["optimized_prompt"]
        logger.info(
            "[RL] strategy=%s decision=%s",
            optimized["strategy"],
            optimized["decision"],
        )

        ad_copy = generate_ad_copy(prompt_for_generation)

        subject_bbox = detect_subject_bbox(image_bytes)
        if subject_bbox:
            logger.info("Subject bbox: %s", subject_bbox)
        else:
            logger.info("No subject bbox detected; using brightness-based layout.")

        poster_bytes = compose_ad_poster(
            image_bytes=image_bytes,
            headline=ad_copy["headline"],
            description=ad_copy["description"],
            cta=ad_copy["cta"],
            company_email=company_email,
            company_phone=company_phone,
            company_address=company_address,
            company_website=company_website,
            subject_bbox=subject_bbox,
        )

        if not poster_bytes:
            logger.info("Poster composition failed; using Pillow fallback card.")
            poster_bytes = create_ad_card(
                headline=ad_copy["headline"],
                description=ad_copy["description"],
                cta=ad_copy["cta"],
                company_email=company_email,
                company_phone=company_phone,
                company_address=company_address,
                company_website=company_website,
            )

        filename = f"{uuid.uuid4().hex}.png"
        filepath = os.path.join(OUTPUT_DIR, filename)
        with open(filepath, "wb") as f:
            f.write(poster_bytes)

        generation_id = reward_model.create_generation(
            mode="image",
            original_prompt=context_prompt,
            optimized_prompt=prompt_for_generation,
            headline=ad_copy["headline"],
            description=ad_copy["description"],
            cta=ad_copy["cta"],
            strategy=optimized["strategy"],
            metadata={
                "platform": platform,
                "decision": optimized["decision"],
                "keywords": optimized["keywords"],
                "objects": objects,
                "caption": caption,
                "filename": file.filename,
            },
        )

        return AdResponse(
            headline=ad_copy["headline"],
            description=ad_copy["description"],
            cta=ad_copy["cta"],
            image_url=f"/output/{filename}",
            platform=platform,
            company_email=company_email,
            company_phone=company_phone,
            company_address=company_address,
            company_website=company_website,
            generation_id=generation_id,
            optimized_prompt=prompt_for_generation,
            prompt_strategy=optimized["strategy"],
        )

    except Exception as e:
        logger.error("Detect endpoint error: %s", e)
        raise HTTPException(status_code=500, detail=str(e))
