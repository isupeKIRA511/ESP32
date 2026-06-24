from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import verify_device_token
from app.models.command import RobotCommand
from app.models.image import Image
from app.models.robot import Robot
from app.models.telemetry import Telemetry
from app.schemas.common import CommandAckIn, RobotControlIn
from app.services.command_service import SUPPORTED_COMMANDS, validate_command
from app.services.formatters import command_dict
from app.services.yolo_service import yolo_service
from app.utils.time_utils import as_utc, iso, utc_now

router = APIRouter(prefix="/api/robot", tags=["robot"])


@router.get("/status")
def robot_status(robotId: str = "iraqi-wall-e", db: Session = Depends(get_db)):
    robot = db.scalar(select(Robot).where(Robot.robot_id == robotId))
    latest = db.scalar(
        select(Telemetry).where(Telemetry.robot_id == robotId).order_by(Telemetry.created_at.desc(), Telemetry.id.desc())
    )
    latest_image = db.scalar(select(Image).where(Image.robot_id == robotId).order_by(Image.created_at.desc(), Image.id.desc()))
    now = utc_now()
    latest_created_at = as_utc(latest.created_at) if latest else None
    latest_image_created_at = as_utc(latest_image.created_at) if latest_image else None
    online = bool(latest_created_at and (now - latest_created_at) <= timedelta(seconds=10))
    camera_active = bool(latest_image_created_at and (now - latest_image_created_at) <= timedelta(seconds=20))
    ai_running = yolo_service.loaded and not yolo_service.last_error
    return {
        "robotId": robotId,
        "name": robot.name if robot else "IRAQI WALL-E",
        "online": online,
        "mode": latest.mode if latest else (robot.mode if robot else "manual"),
        "battery": latest.battery_percent if latest else (robot.battery_percent if robot else None),
        "batteryVoltage": latest.battery_voltage if latest else (robot.battery_voltage if robot else None),
        "gpsStatus": latest.gps_status if latest else (robot.gps_status if robot else "unknown"),
        "cameraStatus": "active" if camera_active else "inactive",
        "aiStatus": "running" if ai_running else "stopped",
        "esp32Status": latest.esp32_status if latest else (robot.esp32_status if robot else "unknown"),
        "lastSeen": iso(latest.created_at if latest else (robot.last_seen if robot else None)),
        "lat": latest.latitude if latest else None,
        "lng": latest.longitude if latest else None,
        "speed": latest.speed if latest else None,
        "soilTemperature": latest.soil_temperature if latest else None,
        "soilMoisture": latest.soil_moisture if latest else None,
        "soilHumidity": latest.soil_humidity if latest else None,
        "soilPH": latest.soil_ph if latest else None,
        "obstacleDistance": latest.obstacle_distance if latest else None,
    }


@router.post("/control")
def control(payload: RobotControlIn, db: Session = Depends(get_db)):
    if not validate_command(payload.command):
        raise HTTPException(
            status_code=400,
            detail={"error": "unsupported_command", "message": f"Supported commands: {sorted(SUPPORTED_COMMANDS)}"},
        )
    item = RobotCommand(robot_id=payload.robot_id, command=payload.command, source="dashboard", status="pending")
    db.add(item)
    db.commit()
    db.refresh(item)
    return command_dict(item)


@router.get("/command/latest")
def latest_command(robotId: str = "iraqi-wall-e", db: Session = Depends(get_db)):
    item = db.scalar(
        select(RobotCommand)
        .where(RobotCommand.robot_id == robotId, RobotCommand.status == "pending")
        .order_by(RobotCommand.created_at.desc(), RobotCommand.id.desc())
    )
    if item is None:
        return {"commandId": None, "command": "none", "createdAt": None}
    return {"commandId": item.id, "command": item.command, "createdAt": iso(item.created_at)}


@router.post("/command/ack", dependencies=[Depends(verify_device_token)])
def ack_command(payload: CommandAckIn, db: Session = Depends(get_db)):
    item = db.get(RobotCommand, payload.command_id)
    if item is None or item.robot_id != payload.robot_id:
        raise HTTPException(status_code=404, detail={"error": "command_not_found", "message": "Command not found"})
    item.status = payload.status
    item.executed_at = utc_now()
    db.commit()
    db.refresh(item)
    return command_dict(item)
