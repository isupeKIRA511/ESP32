from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.detection import Detection
from app.models.disease_report import DiseaseReport
from app.models.image import Image
from app.schemas.common import DiseaseAnalyzeIn
from app.services import disease_api_service
from app.services.formatters import disease_report_dict

router = APIRouter(prefix="/api/disease", tags=["disease"])


@router.post("/analyze")
def analyze(payload: DiseaseAnalyzeIn, db: Session = Depends(get_db)):
    detection = db.get(Detection, payload.detection_id)
    if detection is None:
        raise HTTPException(status_code=404, detail={"error": "detection_not_found", "message": "Detection not found"})
    image_id = payload.image_id or detection.image_id
    image = db.get(Image, image_id) if image_id else None
    if image is None:
        raise HTTPException(status_code=404, detail={"error": "image_not_found", "message": "Image not found"})
    path = (detection.crop_path or image.image_path).lstrip("/")
    result = disease_api_service.analyze_image(path)
    report = DiseaseReport(detection_id=detection.id, image_id=image.id, **disease_api_service.report_fields(result))
    db.add(report)
    db.commit()
    db.refresh(report)
    return disease_report_dict(report)


@router.get("/report/{detectionId}")
def report_by_detection(detectionId: int, db: Session = Depends(get_db)):
    item = db.scalar(
        select(DiseaseReport).where(DiseaseReport.detection_id == detectionId).order_by(DiseaseReport.created_at.desc())
    )
    if item is None:
        raise HTTPException(status_code=404, detail={"error": "report_not_found", "message": "Disease report not found"})
    return disease_report_dict(item)

