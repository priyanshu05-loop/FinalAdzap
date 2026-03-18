from ultralytics import YOLO
from PIL import Image
import io
import logging

logger = logging.getLogger(__name__)

# Load model once at module level (singleton)
_model = None


def _get_model():
    global _model
    if _model is None:
        logger.info("Loading YOLO model...")
        _model = YOLO("yolov8n.pt")
        logger.info("YOLO model loaded.")
    return _model


def detect_objects(image_bytes: bytes) -> list[str]:
    """Run YOLO object detection on image bytes, return list of detected class names."""
    try:
        model = _get_model()
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        results = model(image, verbose=False)

        detected = set()
        for result in results:
            for box in result.boxes:
                cls_id = int(box.cls[0])
                cls_name = model.names[cls_id]
                detected.add(cls_name)

        objects = list(detected)
        logger.info(f"YOLO detected: {objects}")
        return objects

    except Exception as e:
        logger.error(f"YOLO detection failed: {e}")
        return []
