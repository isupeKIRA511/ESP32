from app.models.alert import Alert
from app.models.command import RobotCommand
from app.models.detection import Detection
from app.models.disease_report import DiseaseReport
from app.models.image import Image
from app.models.telemetry import Telemetry
from app.utils.time_utils import iso


def telemetry_dict(item: Telemetry | None) -> dict | None:
    if item is None:
        return None
    return {
        "id": item.id,
        "robotId": item.robot_id,
        "lat": item.latitude,
        "lng": item.longitude,
        "speed": item.speed,
        "soilTemperature": item.soil_temperature,
        "soilMoisture": item.soil_moisture,
        "soilHumidity": item.soil_humidity,
        "soilPH": item.soil_ph,
        "obstacleDistance": item.obstacle_distance,
        "battery": item.battery_percent,
        "batteryVoltage": item.battery_voltage,
        "mode": item.mode,
        "gpsStatus": item.gps_status,
        "esp32Status": item.esp32_status,
        "createdAt": iso(item.created_at),
    }


def image_dict(item: Image | None) -> dict | None:
    if item is None:
        return None
    return {
        "id": item.id,
        "robotId": item.robot_id,
        "imagePath": item.image_path,
        "predictionImagePath": item.prediction_image_path,
        "originalFilename": item.original_filename,
        "lat": item.latitude,
        "lng": item.longitude,
        "source": item.source,
        "capturedAt": iso(item.captured_at),
        "createdAt": iso(item.created_at),
    }


def detection_dict(item: Detection, image_url: str | None = None) -> dict:
    data = {
        "id": item.id,
        "robotId": item.robot_id,
        "imageId": item.image_id,
        "rawClassName": item.raw_class_name,
        "category": item.category,
        "confidence": item.confidence,
        "box": [item.x1, item.y1, item.x2, item.y2],
        "lat": item.latitude,
        "lng": item.longitude,
        "status": item.status,
        "action": item.action,
        "cropPath": item.crop_path,
        "createdAt": iso(item.created_at),
    }
    if image_url is not None:
        data["imageUrl"] = image_url
    return data


def alert_dict(item: Alert) -> dict:
    return {
        "id": item.id,
        "robotId": item.robot_id,
        "detectionId": item.detection_id,
        "alertType": item.alert_type,
        "priority": item.priority,
        "title": item.title,
        "message": item.message,
        "lat": item.latitude,
        "lng": item.longitude,
        "imageId": item.image_id,
        "isResolved": item.is_resolved,
        "createdAt": iso(item.created_at),
        "resolvedAt": iso(item.resolved_at),
    }


def command_dict(item: RobotCommand) -> dict:
    return {
        "commandId": item.id,
        "robotId": item.robot_id,
        "command": item.command,
        "source": item.source,
        "status": item.status,
        "createdAt": iso(item.created_at),
        "executedAt": iso(item.executed_at),
    }


def disease_report_dict(item: DiseaseReport) -> dict:
    return {
        "id": item.id,
        "detectionId": item.detection_id,
        "imageId": item.image_id,
        "possibleDiseaseName": item.possible_disease_name,
        "symptoms": item.symptoms,
        "severity": item.severity,
        "recommendedAction": item.recommended_action,
        "externalConfidence": item.external_confidence,
        "externalApiProvider": item.external_api_provider,
        "externalApiResponseJson": item.external_api_response_json,
        "createdAt": iso(item.created_at),
    }

