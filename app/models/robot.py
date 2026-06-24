from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.utils.time_utils import utc_now


class Robot(Base):
    __tablename__ = "robots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    robot_id: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120), default="IRAQI WALL-E")
    status: Mapped[str] = mapped_column(String(40), default="offline")
    mode: Mapped[str] = mapped_column(String(40), default="manual")
    battery_percent: Mapped[int] = mapped_column(Integer, nullable=True)
    battery_voltage: Mapped[float] = mapped_column(Float, nullable=True)
    esp32_status: Mapped[str] = mapped_column(String(40), nullable=True)
    camera_status: Mapped[str] = mapped_column(String(40), nullable=True)
    gps_status: Mapped[str] = mapped_column(String(40), nullable=True)
    ai_status: Mapped[str] = mapped_column(String(40), nullable=True)
    last_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)
