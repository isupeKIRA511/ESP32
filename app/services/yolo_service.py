import shutil
import time
from pathlib import Path
from typing import Any

from app.config import settings
from app.services.file_utils import ensure_dirs
from app.utils.class_mapper import CATEGORY_DISEASE, map_yolo_class


class YoloService:
    def __init__(self) -> None:
        self.model: Any | None = None
        self.model_path = settings.yolo_model_path
        self.confidence_threshold = settings.yolo_confidence_threshold
        self.loaded = False
        self.classes: list[str] = []
        self.last_inference_ms: float | None = None
        self.last_error: str | None = None

    def load(self, model_path: str | None = None) -> None:
        self.model_path = model_path or self.model_path
        self.model = None
        self.loaded = False
        self.classes = []
        if not Path(self.model_path).exists():
            self.last_error = f"YOLO model file not found at {self.model_path}"
            return
        try:
            from ultralytics import YOLO

            self.model = YOLO(self.model_path)
            names = getattr(self.model, "names", {}) or {}
            self.classes = list(names.values()) if isinstance(names, dict) else list(names)
            self.loaded = True
            self.last_error = None
        except Exception as exc:
            self.last_error = f"Failed to load YOLO model: {exc}"

    def set_confidence_threshold(self, threshold: float) -> None:
        self.confidence_threshold = threshold

    def infer(self, image_path: str, prediction_path: str, crop_dir: str) -> list[dict]:
        ensure_dirs(str(Path(prediction_path).parent), crop_dir)
        if not self.loaded or self.model is None:
            if not Path(prediction_path).exists():
                shutil.copyfile(image_path, prediction_path)
            return []
        start = time.perf_counter()
        try:
            import cv2

            results = self.model(image_path, conf=self.confidence_threshold, verbose=False)
            result = results[0] if results else None
            if result is None:
                shutil.copyfile(image_path, prediction_path)
                return []
            plotted = result.plot()
            cv2.imwrite(prediction_path, plotted)
            source = cv2.imread(image_path)
            detections: list[dict] = []
            boxes = getattr(result, "boxes", None)
            names = getattr(result, "names", {}) or {}
            if boxes is None:
                return detections
            for index, box in enumerate(boxes):
                xyxy = box.xyxy[0].tolist()
                class_id = int(box.cls[0].item())
                confidence = float(box.conf[0].item())
                raw_class_name = names.get(class_id, str(class_id)) if isinstance(names, dict) else str(class_id)
                category = map_yolo_class(raw_class_name)
                crop_path = None
                if category == CATEGORY_DISEASE and source is not None:
                    x1, y1, x2, y2 = [max(0, int(value)) for value in xyxy]
                    crop = source[y1:y2, x1:x2]
                    if crop.size:
                        crop_path = str(Path(crop_dir) / f"{Path(image_path).stem}_crop_{index}.jpg")
                        cv2.imwrite(crop_path, crop)
                detections.append(
                    {
                        "rawClassName": raw_class_name,
                        "category": category,
                        "confidence": confidence,
                        "box": xyxy,
                        "cropPath": crop_path,
                    }
                )
            return detections
        except Exception as exc:
            self.last_error = f"YOLO inference failed: {exc}"
            if not Path(prediction_path).exists():
                shutil.copyfile(image_path, prediction_path)
            return []
        finally:
            self.last_inference_ms = round((time.perf_counter() - start) * 1000, 2)

    def status(self) -> dict:
        return {
            "modelName": "agri_yolo_v1",
            "modelType": "YOLO",
            "modelPath": self.model_path,
            "loaded": self.loaded,
            "classes": self.classes,
            "confidenceThreshold": self.confidence_threshold,
            "lastInferenceMs": self.last_inference_ms,
            "lastError": self.last_error,
        }


yolo_service = YoloService()

