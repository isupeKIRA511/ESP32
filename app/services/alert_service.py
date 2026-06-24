from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.utils.class_mapper import CATEGORY_DISEASE, CATEGORY_INSECT, CATEGORY_RODENT, CATEGORY_WEED


def create_alert(
    db: Session,
    *,
    robot_id: str,
    alert_type: str,
    title: str,
    message: str,
    priority: str = "medium",
    detection_id: int | None = None,
    image_id: int | None = None,
    lat: float | None = None,
    lng: float | None = None,
) -> Alert:
    alert = Alert(
        robot_id=robot_id,
        detection_id=detection_id,
        alert_type=alert_type,
        priority=priority,
        title=title,
        message=message,
        latitude=lat,
        longitude=lng,
        image_id=image_id,
    )
    db.add(alert)
    return alert


def create_detection_alert(db: Session, detection, image_id: int | None) -> Alert | None:
    if detection.category == CATEGORY_DISEASE:
        return create_alert(
            db,
            robot_id=detection.robot_id,
            detection_id=detection.id,
            image_id=image_id,
            alert_type="disease",
            priority="medium",
            title="Plant disease detected",
            message=f"Disease candidate detected: {detection.raw_class_name or 'unknown disease'}",
            lat=detection.latitude,
            lng=detection.longitude,
        )
    if detection.category == CATEGORY_WEED:
        return create_alert(
            db,
            robot_id=detection.robot_id,
            detection_id=detection.id,
            image_id=image_id,
            alert_type="weed",
            priority="medium",
            title="Weed detected",
            message="Weed or harmful plant detected on robot path",
            lat=detection.latitude,
            lng=detection.longitude,
        )
    if detection.category == CATEGORY_INSECT:
        return create_alert(
            db,
            robot_id=detection.robot_id,
            detection_id=detection.id,
            image_id=image_id,
            alert_type="insect",
            priority="medium",
            title="Insect detected",
            message="Possible harmful insect detected",
            lat=detection.latitude,
            lng=detection.longitude,
        )
    if detection.category == CATEGORY_RODENT:
        return create_alert(
            db,
            robot_id=detection.robot_id,
            detection_id=detection.id,
            image_id=image_id,
            alert_type="rodent",
            priority="high",
            title="Rodent detected",
            message="High priority rodent detection",
            lat=detection.latitude,
            lng=detection.longitude,
        )
    return None

