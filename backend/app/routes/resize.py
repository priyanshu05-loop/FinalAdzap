from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from app.models.schemas import ResizeRequest, ResizeResponse
from app.utils.resize import resize_image, get_platform_sizes, PLATFORM_SIZES
import uuid
import os
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)


@router.post("/resize", response_model=ResizeResponse)
async def resize_ad(request: ResizeRequest):
    """Resize an existing ad image to the specified social media platform dimensions."""
    try:
        # Strip leading slash and build local path
        relative_path = request.image_url.lstrip("/")
        local_path = os.path.join(os.getcwd(), relative_path)

        if not os.path.exists(local_path):
            raise HTTPException(status_code=404, detail="Image not found.")

        with open(local_path, "rb") as f:
            image_bytes = f.read()

        resized_bytes = resize_image(image_bytes, request.platform)

        filename = f"{uuid.uuid4().hex}_{request.platform}.png"
        filepath = os.path.join(OUTPUT_DIR, filename)
        with open(filepath, "wb") as f:
            f.write(resized_bytes)

        w, h = PLATFORM_SIZES.get(request.platform.lower(), (1080, 1080))

        return ResizeResponse(
            image_url=f"/output/{filename}",
            platform=request.platform,
            width=w,
            height=h,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Resize endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/platforms")
async def get_platforms():
    """Return all supported platform sizes."""
    return get_platform_sizes()
