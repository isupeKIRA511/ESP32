import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


def _bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, str(default)))
    except ValueError:
        return default


def _cors_origins() -> list[str]:
    raw = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000")
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./iraqi_walle.db")
    backend_host: str = os.getenv("BACKEND_HOST", "0.0.0.0")
    backend_port: int = int(os.getenv("BACKEND_PORT", "5000"))
    yolo_model_path: str = os.getenv("YOLO_MODEL_PATH", "models/best.pt")
    yolo_confidence_threshold: float = _float("YOLO_CONFIDENCE_THRESHOLD", 0.25)
    enable_external_disease_api: bool = _bool("ENABLE_EXTERNAL_DISEASE_API", False)
    external_disease_api_url: str = os.getenv("EXTERNAL_DISEASE_API_URL", "")
    external_disease_api_key: str = os.getenv("EXTERNAL_DISEASE_API_KEY", "")
    device_api_token: str = os.getenv("DEVICE_API_TOKEN", "change-this-token")
    upload_dir: str = os.getenv("UPLOAD_DIR", "uploads/images")
    prediction_dir: str = os.getenv("PREDICTION_DIR", "uploads/predictions")
    crop_dir: str = os.getenv("CROP_DIR", "uploads/crops")
    cors_origins: list[str] = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "cors_origins", _cors_origins())


settings = Settings()

