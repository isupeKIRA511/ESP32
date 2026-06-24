import shutil
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.dependencies import verify_device_token
from app.models.command import RobotCommand
from app.models.detection import Detection
from app.models.disease_report import DiseaseReport
from app.models.image import Image
from app.models.telemetry import Telemetry
from app.schemas.common import CaptureRequestIn
from app.services import disease_api_service
from app.services.alert_service import create_detection_alert
from app.services.file_utils import ensure_dirs, safe_upload_name
from app.services.formatters import detection_dict, image_dict
from app.services.yolo_service import yolo_service
from app.utils.class_mapper import CATEGORY_DISEASE

router = APIRouter(prefix="/api/images", tags=["images"])


def _latest_gps(db: Session, robot_id: str) -> tuple[float | None, float | None]:
    latest = db.scalar(
        select(Telemetry).where(Telemetry.robot_id == robot_id).order_by(Telemetry.created_at.desc(), Telemetry.id.desc())
    )
    if latest is None:
        return None, None
    return latest.latitude, latest.longitude


@router.post("", dependencies=[Depends(verify_device_token)])
async def upload_image(
    robotId: str = Form(default="iraqi-wall-e"),
    lat: float | None = Form(default=None),
    lng: float | None = Form(default=None),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    ensure_dirs(settings.upload_dir, settings.prediction_dir, settings.crop_dir)
    if lat is None or lng is None:
        latest_lat, latest_lng = _latest_gps(db, robotId)
        lat = lat if lat is not None else latest_lat
        lng = lng if lng is not None else latest_lng
    filename = safe_upload_name(image.filename)
    saved_path = Path(settings.upload_dir) / filename
    prediction_path = Path(settings.prediction_dir) / f"{saved_path.stem}_prediction.jpg"
    with saved_path.open("wb") as output:
        shutil.copyfileobj(image.file, output)
    image_row = Image(
        robot_id=robotId,
        image_path=f"/{saved_path.as_posix()}",
        prediction_image_path=f"/{prediction_path.as_posix()}",
        original_filename=image.filename,
        latitude=lat,
        longitude=lng,
        source="esp32-cam",
    )
    db.add(image_row)
    db.flush()
    inferred = yolo_service.infer(saved_path.as_posix(), prediction_path.as_posix(), settings.crop_dir)
    response_detections = []
    for detected in inferred:
        x1, y1, x2, y2 = detected["box"]
        detection = Detection(
            robot_id=robotId,
            image_id=image_row.id,
            raw_class_name=detected["rawClassName"],
            category=detected["category"],
            confidence=detected["confidence"],
            x1=x1,
            y1=y1,
            x2=x2,
            y2=y2,
            latitude=lat,
            longitude=lng,
            status="saved",
            action="saved",
            crop_path=f"/{detected['cropPath']}" if detected.get("cropPath") else None,
        )
        db.add(detection)
        db.flush()
        alert = create_detection_alert(db, detection, image_row.id)
        if alert:
            detection.action = "alert_created"
        if detection.category == CATEGORY_DISEASE:
            analysis_path = detected.get("cropPath") or saved_path.as_posix()
            result = disease_api_service.analyze_image(analysis_path)
            report = DiseaseReport(detection_id=detection.id, image_id=image_row.id, **disease_api_service.report_fields(result))
            db.add(report)
            detection.action = "alert_created_external_analysis_sent" if result.get("ok") else "alert_created_external_analysis_skipped"
        response_detections.append(detection)
    db.commit()
    db.refresh(image_row)
    return {
        "imageId": image_row.id,
        "imagePath": image_row.image_path,
        "predictionImagePath": image_row.prediction_image_path,
        "lat": image_row.latitude,
        "lng": image_row.longitude,
        "detections": [detection_dict(item) for item in response_detections],
        "ai": yolo_service.status(),
    }


@router.post("/capture")
def capture_request(payload: CaptureRequestIn, db: Session = Depends(get_db)):
    item = RobotCommand(robot_id=payload.robot_id, command="capture_image", source="dashboard", status="pending")
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"message": "capture command queued", "commandId": item.id, "robotId": item.robot_id}


@router.get("/latest")
def latest_image(robotId: str = "iraqi-wall-e", db: Session = Depends(get_db)):
    item = db.scalar(select(Image).where(Image.robot_id == robotId).order_by(Image.created_at.desc(), Image.id.desc()))
    if item is None:
        raise HTTPException(status_code=404, detail={"error": "image_not_found", "message": "No image found"})
    return image_dict(item)


@router.get("/{imageId}")
def get_image(imageId: int, db: Session = Depends(get_db)):
    item = db.get(Image, imageId)
    if item is None:
        raise HTTPException(status_code=404, detail={"error": "image_not_found", "message": "Image not found"})
    detections = db.scalars(select(Detection).where(Detection.image_id == imageId).order_by(Detection.id.asc())).all()
    data = image_dict(item)
    data["detections"] = [detection_dict(detection) for detection in detections]
    return data

