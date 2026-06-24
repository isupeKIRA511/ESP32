from datetime import date, datetime, time, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import verify_device_token
from app.models.robot import Robot
from app.models.telemetry import Telemetry
from app.schemas.common import TelemetryIn
from app.services.alert_service import create_alert
from app.services.formatters import telemetry_dict
from app.utils.time_utils import iso, utc_now

router = APIRouter(prefix="/api/telemetry", tags=["telemetry"])


def _get_or_create_robot(db: Session, robot_id: str) -> Robot:
    robot = db.scalar(select(Robot).where(Robot.robot_id == robot_id))
    if robot is None:
        robot = Robot(robot_id=robot_id, name="IRAQI WALL-E")
        db.add(robot)
        db.flush()
    return robot


@router.post("", dependencies=[Depends(verify_device_token)])
def receive_telemetry(payload: TelemetryIn, db: Session = Depends(get_db)):
    item = Telemetry(
        robot_id=payload.robot_id,
        latitude=payload.lat,
        longitude=payload.lng,
        speed=payload.speed,
        soil_temperature=payload.soil_temperature,
        soil_moisture=payload.soil_moisture,
        soil_humidity=payload.soil_humidity,
        soil_ph=payload.soil_ph,
        obstacle_distance=payload.obstacle_distance,
        battery_percent=payload.battery,
        battery_voltage=payload.battery_voltage,
        mode=payload.mode,
        gps_status=payload.gps_status,
        esp32_status=payload.esp32_status,
    )
    db.add(item)
    robot = _get_or_create_robot(db, payload.robot_id)
    robot.status = "online"
    robot.mode = payload.mode or robot.mode
    robot.battery_percent = payload.battery
    robot.battery_voltage = payload.battery_voltage
    robot.gps_status = payload.gps_status
    robot.esp32_status = payload.esp32_status
    robot.last_seen = utc_now()
    if payload.battery is not None and payload.battery < 20:
        create_alert(
            db,
            robot_id=payload.robot_id,
            alert_type="low_battery",
            priority="high",
            title="Low battery",
            message=f"Battery is low: {payload.battery}%",
            lat=payload.lat,
            lng=payload.lng,
        )
    if payload.gps_status == "no_signal":
        create_alert(
            db,
            robot_id=payload.robot_id,
            alert_type="gps_lost",
            priority="medium",
            title="GPS signal lost",
            message="Robot reported GPS status no_signal",
            lat=payload.lat,
            lng=payload.lng,
        )
    db.commit()
    db.refresh(item)
    return {"message": "telemetry saved", "telemetry": telemetry_dict(item)}


@router.get("/latest")
def latest_telemetry(robotId: str = "iraqi-wall-e", db: Session = Depends(get_db)):
    item = db.scalar(
        select(Telemetry).where(Telemetry.robot_id == robotId).order_by(Telemetry.created_at.desc(), Telemetry.id.desc())
    )
    if item is None:
        raise HTTPException(status_code=404, detail={"error": "telemetry_not_found", "message": "No telemetry found"})
    return telemetry_dict(item)


@router.get("/history")
def telemetry_history(robotId: str = "iraqi-wall-e", limit: int = Query(100, ge=1, le=1000), db: Session = Depends(get_db)):
    items = db.scalars(
        select(Telemetry)
        .where(Telemetry.robot_id == robotId)
        .order_by(Telemetry.created_at.desc(), Telemetry.id.desc())
        .limit(limit)
    ).all()
    return [telemetry_dict(item) for item in items]


@router.get("/path")
def telemetry_path(
    robotId: str = "iraqi-wall-e",
    fromDate: date | None = None,
    toDate: date | None = None,
    db: Session = Depends(get_db),
):
    query = select(Telemetry).where(
        Telemetry.robot_id == robotId,
        Telemetry.latitude.is_not(None),
        Telemetry.longitude.is_not(None),
    )
    if fromDate:
        query = query.where(Telemetry.created_at >= datetime.combine(fromDate, time.min, tzinfo=timezone.utc))
    if toDate:
        query = query.where(Telemetry.created_at <= datetime.combine(toDate, time.max, tzinfo=timezone.utc))
    items = db.scalars(query.order_by(Telemetry.created_at.asc(), Telemetry.id.asc())).all()
    return [
        {"id": item.id, "robotId": item.robot_id, "lat": item.latitude, "lng": item.longitude, "createdAt": iso(item.created_at)}
        for item in items
    ]

