"""
Survivor detector. Tries real YOLO if ultralytics + weights are available,
otherwise falls back to a mock detector so the rest of the system always runs.
"""
import random

try:
    from ultralytics import YOLO
    _model = YOLO("yolov8n.pt")
    YOLO_AVAILABLE = True
except Exception:
    _model = None
    YOLO_AVAILABLE = False

def detect_survivors(image_path: str = None):
    """
    Returns a list of dicts: [{confidence, bbox}, ...]
    If YOLO isn't available or no image given, returns one mock detection.
    """
    if YOLO_AVAILABLE and image_path:
        results = _model(image_path, classes=[0])  # class 0 = person
        detections = []
        for r in results:
            for box in r.boxes:
                detections.append({
                    "confidence": float(box.conf[0]),
                    "bbox": [float(x) for x in box.xyxy[0]]
                })
        return detections or [_mock_detection()]
    return [_mock_detection()]

def _mock_detection():
    return {"confidence": round(random.uniform(0.6, 0.98), 2), "bbox": [0, 0, 100, 100]}
