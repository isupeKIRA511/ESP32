from datetime import date, datetime, time, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.detection import Detection
from app.models.image import Image
from app.services.formatters import detection_dict

router = APIRouter(prefix="/api/detections", tags=["detections"])


def _apply_detection_filters(query, robotId, category, fromDate, toDate, minConfidence):
    if robotId:
        query = query.where(Detection.robot_id == robotId)
    if category:
        query = query.where(Detection.category == category)
    if fromDate:
        query = query.where(Detection.created_at >= datetime.combine(fromDate, time.min, tzinfo=timezone.utc))
    if toDate:
        query = query.where(Detection.created_at <= datetime.combine(toDate, time.max, tzinfo=timezone.utc))
    if minConfidence is not None:
        query = query.where(Detection.confidence >= minConfidence)
    return query


@router.get("/map")
def map_detections(
    robotId: str = "iraqi-wall-e",
    fromDate: date | None = None,
    toDate: date | None = None,
    db: Session = Depends(get_db),
):
    query = select(Detection, Image).join(Image, Image.id == Detection.image_id, isouter=True).where(
        Detection.robot_id == robotId,
        Detection.latitude.is_not(None),
        Detection.longitude.is_not(None),
    )
    if fromDate:
        query = query.where(Detection.created_at >= datetime.combine(fromDate, time.min, tzinfo=timezone.utc))
    if toDate:
        query = query.where(Detection.created_at <= datetime.combine(toDate, time.max, tzinfo=timezone.utc))
    rows = db.execute(query.order_by(Detection.created_at.desc(), Detection.id.desc())).all()
    return [
        {
            "id": detection.id,
            "category": detection.category,
            "confidence": detection.confidence,
            "lat": detection.latitude,
            "lng": detection.longitude,
            "createdAt": detection.created_at.isoformat(),
            "imageUrl": image.prediction_image_path if image else None,
        }
        for detection, image in rows
    ]


@router.get("")
def list_detections(
    robotId: str | None = None,
    category: str | None = None,
    fromDate: date | None = None,
    toDate: date | None = None,
    minConfidence: float | None = None,
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    query = _apply_detection_filters(select(Detection), robotId, category, fromDate, toDate, minConfidence)
    items = db.scalars(query.order_by(Detection.created_at.desc(), Detection.id.desc()).limit(limit)).all()
    return [detection_dict(item) for item in items]


@router.get("/{detectionId}")
def get_detection(detectionId: int, db: Session = Depends(get_db)):
    item = db.get(Detection, detectionId)
    if item is None:
        raise HTTPException(status_code=404, detail={"error": "detection_not_found", "message": "Detection not found"})
    return detection_dict(item)

