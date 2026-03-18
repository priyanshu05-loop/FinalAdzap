from transformers import BlipProcessor, BlipForConditionalGeneration
from PIL import Image
import torch
import io
import logging

logger = logging.getLogger(__name__)

_processor = None
_model = None


def _get_blip():
    global _processor, _model
    if _processor is None or _model is None:
        logger.info("Loading BLIP captioning model...")
        _processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
        _model = BlipForConditionalGeneration.from_pretrained(
            "Salesforce/blip-image-captioning-base"
        )
        _model.eval()
        logger.info("BLIP model loaded.")
    return _processor, _model


def generate_caption(image_bytes: bytes) -> str:
    """Generate a one-line image caption using BLIP."""
    try:
        processor, model = _get_blip()
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

        inputs = processor(image, return_tensors="pt")
        with torch.no_grad():
            out = model.generate(**inputs, max_new_tokens=50)

        caption = processor.decode(out[0], skip_special_tokens=True)
        logger.info(f"BLIP caption: {caption}")
        return caption

    except Exception as e:
        logger.error(f"BLIP captioning failed: {e}")
        return "a product image"
