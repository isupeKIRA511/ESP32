from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict


class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True)


class TelemetryIn(CamelModel):
    robotId: str = "iraqi-wall-e"
    lat: Optional[float] = None
    lng: Optional[float] = None
    speed: Optional[float] = None
    soilTemperature: Optional[float] = None
    soilMoisture: Optional[float] = None
    soilHumidity: Optional[float] = None
    soilPH: Optional[float] = None
    obstacleDistance: Optional[float] = None
    battery: Optional[int] = None
    batteryVoltage: Optional[float] = None
    mode: Optional[str] = "auto"
    gpsStatus: Optional[str] = None
    esp32Status: Optional[str] = None

    @property
    def robot_id(self) -> str:
        return self.robotId

    @property
    def soil_temperature(self) -> Optional[float]:
        return self.soilTemperature

    @property
    def soil_moisture(self) -> Optional[float]:
        return self.soilMoisture

    @property
    def soil_humidity(self) -> Optional[float]:
        return self.soilHumidity

    @property
    def soil_ph(self) -> Optional[float]:
        return self.soilPH

    @property
    def obstacle_distance(self) -> Optional[float]:
        return self.obstacleDistance

    @property
    def battery_voltage(self) -> Optional[float]:
        return self.batteryVoltage

    @property
    def gps_status(self) -> Optional[str]:
        return self.gpsStatus

    @property
    def esp32_status(self) -> Optional[str]:
        return self.esp32Status


class RobotControlIn(CamelModel):
    robotId: str = "iraqi-wall-e"
    command: str

    @property
    def robot_id(self) -> str:
        return self.robotId


class CommandAckIn(CamelModel):
    robotId: str = "iraqi-wall-e"
    commandId: int
    status: str = "executed"

    @property
    def robot_id(self) -> str:
        return self.robotId

    @property
    def command_id(self) -> int:
        return self.commandId


class CaptureRequestIn(CamelModel):
    robotId: str = "iraqi-wall-e"

    @property
    def robot_id(self) -> str:
        return self.robotId


class ModelReloadIn(CamelModel):
    modelPath: str = "models/best.pt"

    @property
    def model_path(self) -> str:
        return self.modelPath


class ModelSettingsIn(CamelModel):
    confidenceThreshold: float

    @property
    def confidence_threshold(self) -> float:
        return self.confidenceThreshold


class DiseaseAnalyzeIn(CamelModel):
    detectionId: int
    imageId: Optional[int] = None

    @property
    def detection_id(self) -> int:
        return self.detectionId

    @property
    def image_id(self) -> Optional[int]:
        return self.imageId


class PathQuery(CamelModel):
    robotId: str = "iraqi-wall-e"
    fromDate: Optional[date] = None
    toDate: Optional[date] = None
