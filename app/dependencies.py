from fastapi import Header, HTTPException, status

from app.config import settings


def verify_device_token(x_device_token: str | None = Header(default=None)) -> None:
    if x_device_token != settings.device_api_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "invalid_device_token", "message": "Missing or invalid X-Device-Token header"},
        )

