from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.alert import Alert
from app.services.formatters import alert_dict
from app.utils.time_utils import utc_now

router = APIRouter(prefix="/api/alerts", tags=["alerts"])


@router.get("")
def list_alerts(
    robotId: str | None = None,
    priority: str | None = None,
    resolved: bool | None = None,
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    query = select(Alert)
    if robotId:
        query = query.where(Alert.robot_id == robotId)
    if priority:
        query = query.where(Alert.priority == priority)
    if resolved is not None:
        query = query.where(Alert.is_resolved == resolved)
    items = db.scalars(query.order_by(Alert.created_at.desc(), Alert.id.desc()).limit(limit)).all()
    return [alert_dict(item) for item in items]


@router.patch("/{alertId}/resolve")
def resolve_alert(alertId: int, db: Session = Depends(get_db)):
    item = db.get(Alert, alertId)
    if item is None:
        raise HTTPException(status_code=404, detail={"error": "alert_not_found", "message": "Alert not found"})
    item.is_resolved = True
    item.resolved_at = utc_now()
    db.commit()
    db.refresh(item)
    return alert_dict(item)

