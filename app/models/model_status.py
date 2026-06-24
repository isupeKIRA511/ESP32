from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.utils.time_utils import utc_now


class ModelStatus(Base):
    __tablename__ = "model_status"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    model_name: Mapped[str] = mapped_column(String(120), default="agri_yolo_v1")
    model_path: Mapped[str] = mapped_column(String(500))
    model_type: Mapped[str] = mapped_column(String(40), default="YOLO")
    loaded: Mapped[bool] = mapped_column(Boolean, default=False)
    classes: Mapped[str] = mapped_column(Text, nullable=True)
    confidence_threshold: Mapped[float] = mapped_column(Float, default=0.25)
    last_inference_ms: Mapped[float] = mapped_column(Float, nullable=True)
    last_error: Mapped[str] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)
