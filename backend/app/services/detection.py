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


def detect_subject_bbox(image_bytes: bytes) -> tuple[float, float, float, float] | None:
    """
    Return the bounding box of the largest/most-confident detected object
    as normalized (x1, y1, x2, y2) in range 0.0–1.0.
    Returns None if nothing detected.
    """
    try:
        model = _get_model()
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        W, H = image.size
        results = model(image, verbose=False)

        best_box = None
        best_area = 0.0

        for result in results:
            for box in result.boxes:
                # xyxy absolute coords
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                area = (x2 - x1) * (y2 - y1)
                if area > best_area:
                    best_area = area
                    best_box = (x1 / W, y1 / H, x2 / W, y2 / H)

        if best_box:
            logger.info(f"Subject bbox (normalized): {best_box}")
        else:
            logger.info("No subject detected by YOLO")
        return best_box

    except Exception as e:
        logger.error(f"YOLO bbox detection failed: {e}")
        return None
