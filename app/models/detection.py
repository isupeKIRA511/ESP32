from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.utils.time_utils import utc_now


class Detection(Base):
    __tablename__ = "detections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    robot_id: Mapped[str] = mapped_column(String(80), index=True)
    image_id: Mapped[int] = mapped_column(ForeignKey("images.id"), index=True, nullable=True)
    raw_class_name: Mapped[str] = mapped_column(String(120), nullable=True)
    category: Mapped[str] = mapped_column(String(40), index=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=True)
    x1: Mapped[float] = mapped_column(Float, nullable=True)
    y1: Mapped[float] = mapped_column(Float, nullable=True)
    x2: Mapped[float] = mapped_column(Float, nullable=True)
    y2: Mapped[float] = mapped_column(Float, nullable=True)
    latitude: Mapped[float] = mapped_column(Float, nullable=True)
    longitude: Mapped[float] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(String(40), default="saved")
    action: Mapped[str] = mapped_column(String(120), nullable=True)
    crop_path: Mapped[str] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)
