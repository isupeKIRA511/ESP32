from fastapi import APIRouter

from app.schemas.common import ModelReloadIn, ModelSettingsIn
from app.services.yolo_service import yolo_service

router = APIRouter(prefix="/api/model", tags=["model"])


@router.get("/status")
def status():
    return yolo_service.status()


@router.post("/reload")
def reload_model(payload: ModelReloadIn):
    yolo_service.load(payload.model_path)
    return yolo_service.status()


@router.patch("/settings")
def settings(payload: ModelSettingsIn):
    yolo_service.set_confidence_threshold(payload.confidence_threshold)
    return yolo_service.status()

