from datetime import datetime

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.utils.time_utils import utc_now


class RobotCommand(Base):
    __tablename__ = "robot_commands"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    robot_id: Mapped[str] = mapped_column(String(80), index=True)
    command: Mapped[str] = mapped_column(String(60), index=True)
    source: Mapped[str] = mapped_column(String(40), default="dashboard")
    status: Mapped[str] = mapped_column(String(40), default="pending", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)
    executed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
