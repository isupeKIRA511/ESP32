from datetime import timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.alert import Alert
from app.models.detection import Detection
from app.models.image import Image
from app.models.telemetry import Telemetry
from app.models.weekly_statistic import WeeklyStatistic
from app.utils.class_mapper import CATEGORY_DISEASE, CATEGORY_HEALTHY, CATEGORY_INSECT, CATEGORY_RODENT, CATEGORY_WEED
from app.utils.time_utils import utc_now

router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("/weekly")
def weekly(robotId: str = "iraqi-wall-e", db: Session = Depends(get_db)):
    seeded = db.scalars(select(WeeklyStatistic).where(WeeklyStatistic.robot_id == robotId).order_by(WeeklyStatistic.id.asc())).all()
    if seeded:
        return {
            "days": [
                {
                    "day": item.day,
                    "Healthy": item.healthy,
                    "Disease": item.disease,
                    "Weed": item.weed,
                    "Insect": item.insect,
                    "Rodent": item.rodent,
                }
                for item in seeded
            ]
        }
    start = utc_now() - timedelta(days=6)
    days = []
    for offset in range(7):
        day = (start + timedelta(days=offset)).date()
        counts = {CATEGORY_HEALTHY: 0, CATEGORY_DISEASE: 0, CATEGORY_WEED: 0, CATEGORY_INSECT: 0, CATEGORY_RODENT: 0}
        rows = db.execute(
            select(Detection.category, func.count(Detection.id))
            .where(Detection.robot_id == robotId, func.date(Detection.created_at) == str(day))
            .group_by(Detection.category)
        ).all()
        for category, count in rows:
            if category in counts:
                counts[category] = count
        days.append(
            {
                "day": day.strftime("%A"),
                "Healthy": counts[CATEGORY_HEALTHY],
                "Disease": counts[CATEGORY_DISEASE],
                "Weed": counts[CATEGORY_WEED],
                "Insect": counts[CATEGORY_INSECT],
                "Rodent": counts[CATEGORY_RODENT],
            }
        )
    return {"days": days}


@router.get("/summary")
def summary(robotId: str = "iraqi-wall-e", db: Session = Depends(get_db)):
    total_images = db.scalar(select(func.count(Image.id)).where(Image.robot_id == robotId)) or 0
    total_detections = db.scalar(select(func.count(Detection.id)).where(Detection.robot_id == robotId)) or 0
    counts = dict(
        db.execute(
            select(Detection.category, func.count(Detection.id)).where(Detection.robot_id == robotId).group_by(Detection.category)
        ).all()
    )
    alerts_open = db.scalar(select(func.count(Alert.id)).where(Alert.robot_id == robotId, Alert.is_resolved.is_(False))) or 0
    avg_moisture = db.scalar(select(func.avg(Telemetry.soil_moisture)).where(Telemetry.robot_id == robotId))
    avg_temp = db.scalar(select(func.avg(Telemetry.soil_temperature)).where(Telemetry.robot_id == robotId))
    return {
        "totalImages": total_images,
        "totalDetections": total_detections,
        "healthy": counts.get(CATEGORY_HEALTHY, 0),
        "disease": counts.get(CATEGORY_DISEASE, 0),
        "weed": counts.get(CATEGORY_WEED, 0),
        "insect": counts.get(CATEGORY_INSECT, 0),
        "rodent": counts.get(CATEGORY_RODENT, 0),
        "alertsOpen": alerts_open,
        "averageSoilMoisture": round(avg_moisture, 2) if avg_moisture is not None else None,
        "averageSoilTemperature": round(avg_temp, 2) if avg_temp is not None else None,
    }

