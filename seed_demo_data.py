from datetime import timedelta
from pathlib import Path
import base64

from sqlalchemy import delete

from app.database import SessionLocal, init_db
from app.models.alert import Alert
from app.models.command import RobotCommand
from app.models.detection import Detection
from app.models.disease_report import DiseaseReport
from app.models.image import Image
from app.models.robot import Robot
from app.models.telemetry import Telemetry
from app.models.weekly_statistic import WeeklyStatistic
from app.services.file_utils import ensure_dirs
from app.utils.time_utils import utc_now

ROBOT_ID = "iraqi-wall-e"

TINY_JPEG = (
    "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////"
    "////////////////////////////////////////////2wBDAf//////////////////////////////////////////////////////////////////////////////////////"
    "////////////////////////////////////////////wAARCAABAAEDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAX/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/"
    "9oADAMBAAIQAxAAAAH/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/9oACAEBAAEFAqf/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oACAEDAQE/Aaf/xAAUEQEAAAAAAAA"
    "AAAAAAAAAAAAA/9oACAECAQE/Aaf/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/9oACAEBAAY/Aqf/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/9oACAEBAAE/IV//2gAM"
    "AwEAAgADAAAAEP/EABQRAQAAAAAAAAAAAAAAAAAAABD/2gAIAQMBAT8QH//EABQRAQAAAAAAAAAAAAAAAAAAABD/2gAIAQIBAT8QH//EABQQAQAAAAAAAAAA"
    "AAAAAAAAABD/2gAIAQEAAT8QH//Z"
)


def write_demo_images() -> tuple[str, str]:
    ensure_dirs("uploads/images", "uploads/predictions", "uploads/crops")
    image_path = Path("uploads/images/demo_plant.jpg")
    prediction_path = Path("uploads/predictions/demo_plant_prediction.jpg")
    data = base64.b64decode(TINY_JPEG)
    image_path.write_bytes(data)
    prediction_path.write_bytes(data)
    return f"/{image_path.as_posix()}", f"/{prediction_path.as_posix()}"


def seed() -> None:
    init_db()
    image_path, prediction_path = write_demo_images()
    now = utc_now()
    with SessionLocal() as db:
        for model in [DiseaseReport, Alert, Detection, Image, Telemetry, RobotCommand, WeeklyStatistic]:
            db.execute(delete(model).where(model.robot_id == ROBOT_ID) if hasattr(model, "robot_id") else delete(model))
        robot = db.query(Robot).filter(Robot.robot_id == ROBOT_ID).first()
        if robot is None:
            robot = Robot(robot_id=ROBOT_ID, name="IRAQI WALL-E")
            db.add(robot)
        robot.status = "online"
        robot.mode = "auto"
        robot.battery_percent = 78
        robot.battery_voltage = 7.6
        robot.esp32_status = "connected"
        robot.camera_status = "active"
        robot.gps_status = "active"
        robot.ai_status = "running"
        robot.last_seen = now
        points = [
            (33.315245, 44.366118),
            (33.315330, 44.366240),
            (33.315420, 44.366420),
            (33.315510, 44.366610),
            (33.315640, 44.366730),
        ]
        for index, (lat, lng) in enumerate(points):
            db.add(
                Telemetry(
                    robot_id=ROBOT_ID,
                    latitude=lat,
                    longitude=lng,
                    speed=0.6 + index * 0.1,
                    soil_temperature=27.0 + index * 0.2,
                    soil_moisture=63 - index,
                    soil_humidity=45 + index,
                    soil_ph=6.8,
                    obstacle_distance=75 - index * 3,
                    battery_percent=78 - index,
                    battery_voltage=7.6,
                    mode="auto",
                    gps_status="active",
                    esp32_status="connected",
                    created_at=now - timedelta(minutes=5 - index),
                )
            )
        image = Image(
            robot_id=ROBOT_ID,
            image_path=image_path,
            prediction_image_path=prediction_path,
            original_filename="demo_plant.jpg",
            latitude=points[-1][0],
            longitude=points[-1][1],
            source="demo",
            created_at=now - timedelta(minutes=1),
        )
        db.add(image)
        db.flush()
        demo_detections = [
            ("Alfalfa-Healthy", "Healthy", 0.96, "saved", "normal"),
            ("Alfalfa-Downy_Mildew", "Disease", 0.91, "saved", "alert_created_external_analysis_skipped"),
            ("Weed", "Weed", 0.88, "saved", "alert_created"),
            ("Aphid", "Insect", 0.76, "saved", "alert_created"),
            ("Rat", "Rodent", 0.81, "saved", "alert_created"),
        ]
        for index, (raw, category, confidence, status, action) in enumerate(demo_detections):
            detection = Detection(
                robot_id=ROBOT_ID,
                image_id=image.id,
                raw_class_name=raw,
                category=category,
                confidence=confidence,
                x1=20 + index * 10,
                y1=30 + index * 10,
                x2=120 + index * 10,
                y2=160 + index * 10,
                latitude=points[-1][0] + index * 0.00002,
                longitude=points[-1][1] + index * 0.00002,
                status=status,
                action=action,
                created_at=now - timedelta(minutes=index),
            )
            db.add(detection)
            db.flush()
            if category != "Healthy":
                priority = "high" if category == "Rodent" else "medium"
                db.add(
                    Alert(
                        robot_id=ROBOT_ID,
                        detection_id=detection.id,
                        alert_type=category.lower(),
                        priority=priority,
                        title=f"{category} detected",
                        message=f"Demo {category.lower()} detection for dashboard testing",
                        latitude=detection.latitude,
                        longitude=detection.longitude,
                        image_id=image.id,
                    )
                )
            if category == "Disease":
                db.add(
                    DiseaseReport(
                        detection_id=detection.id,
                        image_id=image.id,
                        possible_disease_name="Downy mildew candidate",
                        symptoms="Leaf discoloration visible in demo data",
                        severity="medium",
                        recommended_action="Inspect plant and isolate affected area",
                        external_api_provider="demo",
                        external_api_response_json='{"source":"seed_demo_data"}',
                    )
                )
        db.add(RobotCommand(robot_id=ROBOT_ID, command="stop", source="dashboard", status="pending"))
        weekly = [
            ("Saturday", 42, 6, 10, 3, 1),
            ("Sunday", 38, 5, 8, 4, 0),
            ("Monday", 45, 3, 9, 2, 1),
            ("Tuesday", 50, 7, 11, 5, 2),
            ("Wednesday", 47, 4, 7, 3, 0),
            ("Thursday", 44, 6, 12, 4, 1),
            ("Friday", 52, 2, 6, 1, 0),
        ]
        for day, healthy, disease, weed, insect, rodent in weekly:
            db.add(
                WeeklyStatistic(
                    robot_id=ROBOT_ID,
                    day=day,
                    healthy=healthy,
                    disease=disease,
                    weed=weed,
                    insect=insect,
                    rodent=rodent,
                )
            )
        db.commit()
    print("Demo data inserted for robot iraqi-wall-e")


if __name__ == "__main__":
    seed()

