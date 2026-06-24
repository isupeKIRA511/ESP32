from datetime import datetime

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.utils.time_utils import utc_now


class WeeklyStatistic(Base):
    __tablename__ = "weekly_statistics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    robot_id: Mapped[str] = mapped_column(String(80), index=True)
    day: Mapped[str] = mapped_column(String(20))
    healthy: Mapped[int] = mapped_column(Integer, default=0)
    disease: Mapped[int] = mapped_column(Integer, default=0)
    weed: Mapped[int] = mapped_column(Integer, default=0)
    insect: Mapped[int] = mapped_column(Integer, default=0)
    rodent: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
