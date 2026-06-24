from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.utils.time_utils import utc_now


class DiseaseReport(Base):
    __tablename__ = "disease_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    detection_id: Mapped[int] = mapped_column(ForeignKey("detections.id"), index=True, nullable=True)
    image_id: Mapped[int] = mapped_column(ForeignKey("images.id"), index=True, nullable=True)
    possible_disease_name: Mapped[str] = mapped_column(String(160), nullable=True)
    symptoms: Mapped[str] = mapped_column(Text, nullable=True)
    severity: Mapped[str] = mapped_column(String(40), nullable=True)
    recommended_action: Mapped[str] = mapped_column(Text, nullable=True)
    external_confidence: Mapped[float] = mapped_column(Float, nullable=True)
    external_api_provider: Mapped[str] = mapped_column(String(120), nullable=True)
    external_api_response_json: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)
