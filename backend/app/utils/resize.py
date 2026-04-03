from PIL import Image
import io
import logging

logger = logging.getLogger(__name__)

PLATFORM_SIZES = {
    "instagram": (1080, 1080),
    "youtube": (1280, 720),
    "facebook": (1200, 628),
    "linkedin": (1104, 736),
    "whatsapp": (512, 512),
    "olx": (1200, 900),
}


def get_platform_sizes() -> dict:
    return {k: {"width": v[0], "height": v[1]} for k, v in PLATFORM_SIZES.items()}


def resize_image(image_bytes: bytes, platform: str) -> bytes:
    """
    Resize image to fit the target platform dimensions.
    Uses thumbnail (preserves aspect ratio) then pastes on background.
    """
    platform = platform.lower()
    target_w, target_h = PLATFORM_SIZES.get(platform, (1080, 1080))

    try:
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

        # Scale to fill, then center-crop
        img_ratio = image.width / image.height
        target_ratio = target_w / target_h

        if img_ratio > target_ratio:
            # Wide image — scale by height
            new_h = target_h
            new_w = int(new_h * img_ratio)
        else:
            # Tall image — scale by width
            new_w = target_w
            new_h = int(new_w / img_ratio)

        image = image.resize((new_w, new_h), Image.LANCZOS)

        # Center crop
        left = (new_w - target_w) // 2
        top = (new_h - target_h) // 2
        image = image.crop((left, top, left + target_w, top + target_h))

        buf = io.BytesIO()
        image.save(buf, format="PNG")
        logger.info(f"Resized to {platform}: {target_w}x{target_h}")
        return buf.getvalue()

    except Exception as e:
        logger.error(f"Resize failed: {e}")
        return image_bytes
