from fastapi import APIRouter

from app.utils.time_utils import iso, utc_now

router = APIRouter(prefix="/api/device", tags=["device"])


@router.get("/ping")
def ping():
    return {"message": "device connection ok", "serverTime": iso(utc_now())}

