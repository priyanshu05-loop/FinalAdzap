from fastapi import APIRouter, HTTPException
import logging
import os
import uuid

from app.models.schemas import AdResponse, TextAdRequest
from app.services.detection import detect_subject_bbox
from app.services.gemini import enhance_prompt_with_gemini, generate_ad_copy, generate_ad_image
from app.services.image_gen import compose_ad_poster, create_ad_card
from app.services.prompt_rl import prompt_optimizer, reward_model
from app.services.stability_ai import generate_image_stability

router = APIRouter()
logger = logging.getLogger(__name__)

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)


@router.post("/generate", response_model=AdResponse)
async def generate_ad(request: TextAdRequest):
    """Text to advertisement with lightweight RL prompt optimization."""
    try:
        logger.info("Generating ad for prompt: %s", request.prompt)

        optimized = prompt_optimizer.optimize_prompt(request.prompt, mode="text")
        prompt_for_generation = optimized["optimized_prompt"]
        logger.info(
            "[RL] strategy=%s decision=%s",
            optimized["strategy"],
            optimized["decision"],
        )

        ad_copy = generate_ad_copy(prompt_for_generation, platform=request.platform)

        logger.info("[PROMPT ENHANCE] Enhancing prompt for image generation...")
        enhanced_image_prompt = enhance_prompt_with_gemini(
            f"{prompt_for_generation} - {ad_copy['headline']}"
        )
        logger.info("[PROMPT ENHANCE] Final prompt preview: %s...", enhanced_image_prompt[:120])

        image_bytes = generate_image_stability(enhanced_image_prompt)

        if not image_bytes:
            logger.info("Stability AI failed; trying Gemini image generation.")
            image_bytes = generate_ad_image(enhanced_image_prompt)

        if not image_bytes:
            logger.info("All AI image generation failed; using Pillow ad card.")
            image_bytes = create_ad_card(
                headline=ad_copy["headline"],
                description=ad_copy["description"],
                cta=ad_copy["cta"],
                company_email=request.company_email,
                company_phone=request.company_phone,
                company_address=request.company_address,
                company_website=request.company_website,
            )
        else:
            logger.info("[YOLO] Detecting subject bounding box for dynamic text placement...")
            subject_bbox = detect_subject_bbox(image_bytes)
            if subject_bbox:
                logger.info("[YOLO] Subject bbox: %s", subject_bbox)
            else:
                logger.info("[YOLO] No subject detected; using brightness analysis.")

            logger.info("[COMPOSE] Overlaying ad copy with dynamic placement...")
            image_bytes = compose_ad_poster(
                image_bytes=image_bytes,
                headline=ad_copy["headline"],
                description=ad_copy["description"],
                cta=ad_copy["cta"],
                platform=request.platform,
                mode="text",
                company_email=request.company_email,
                company_phone=request.company_phone,
                company_address=request.company_address,
                company_website=request.company_website,
                subject_bbox=subject_bbox,
            )

        filename = f"{uuid.uuid4().hex}.png"
        filepath = os.path.join(OUTPUT_DIR, filename)
        with open(filepath, "wb") as f:
            f.write(image_bytes)

        generation_id = reward_model.create_generation(
            mode="text",
            original_prompt=request.prompt,
            optimized_prompt=prompt_for_generation,
            headline=ad_copy["headline"],
            description=ad_copy["description"],
            cta=ad_copy["cta"],
            strategy=optimized["strategy"],
            metadata={
                "platform": request.platform,
                "decision": optimized["decision"],
                "keywords": optimized["keywords"],
                "image_url": f"/output/{filename}",
                "company_email": request.company_email,
                "company_phone": request.company_phone,
                "company_address": request.company_address,
                "company_website": request.company_website,
            },
        )

        return AdResponse(
            headline=ad_copy["headline"],
            description=ad_copy["description"],
            cta=ad_copy["cta"],
            image_url=f"/output/{filename}",
            platform=request.platform,
            mode="text",
            company_email=request.company_email,
            company_phone=request.company_phone,
            company_address=request.company_address,
            company_website=request.company_website,
            generation_id=generation_id,
            optimized_prompt=prompt_for_generation,
            prompt_strategy=optimized["strategy"],
            original_prompt=request.prompt,
        )

    except Exception as e:
        logger.error("Generate endpoint error: %s", e)
        raise HTTPException(status_code=500, detail=str(e))
