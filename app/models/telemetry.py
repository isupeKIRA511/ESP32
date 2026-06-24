from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.utils.time_utils import utc_now


class Telemetry(Base):
    __tablename__ = "telemetry"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    robot_id: Mapped[str] = mapped_column(String(80), index=True)
    latitude: Mapped[float] = mapped_column(Float, nullable=True)
    longitude: Mapped[float] = mapped_column(Float, nullable=True)
    speed: Mapped[float] = mapped_column(Float, nullable=True)
    soil_temperature: Mapped[float] = mapped_column(Float, nullable=True)
    soil_moisture: Mapped[float] = mapped_column(Float, nullable=True)
    soil_humidity: Mapped[float] = mapped_column(Float, nullable=True)
    soil_ph: Mapped[float] = mapped_column(Float, nullable=True)
    obstacle_distance: Mapped[float] = mapped_column(Float, nullable=True)
    battery_percent: Mapped[int] = mapped_column(Integer, nullable=True)
    battery_voltage: Mapped[float] = mapped_column(Float, nullable=True)
    mode: Mapped[str] = mapped_column(String(40), nullable=True)
    gps_status: Mapped[str] = mapped_column(String(40), nullable=True)
    esp32_status: Mapped[str] = mapped_column(String(40), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)
