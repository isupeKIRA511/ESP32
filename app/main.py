from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import init_db
from app.routers import alerts, detections, device, disease, health, images, model, robot, stats, telemetry
from app.services.file_utils import ensure_dirs
from app.services.yolo_service import yolo_service


def create_app() -> FastAPI:
    ensure_dirs(settings.upload_dir, settings.prediction_dir, settings.crop_dir, "logs")
    init_db()
    yolo_service.load(settings.yolo_model_path)

    app = FastAPI(title="IRAQI WALL-E Backend", version="1.0.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(HTTPException)
    async def http_exception_handler(_: Request, exc: HTTPException):
        detail = exc.detail if isinstance(exc.detail, dict) else {"error": "http_error", "message": str(exc.detail)}
        return JSONResponse(status_code=exc.status_code, content=detail)

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(_: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=422,
            content={"error": "validation_error", "message": "Invalid request data", "details": exc.errors()},
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(_: Request, exc: Exception):
        return JSONResponse(status_code=500, content={"error": "internal_server_error", "message": str(exc)})

    app.include_router(health.router)
    app.include_router(device.router)
    app.include_router(robot.router)
    app.include_router(telemetry.router)
    app.include_router(images.router)
    app.include_router(detections.router)
    app.include_router(alerts.router)
    app.include_router(disease.router)
    app.include_router(model.router)
    app.include_router(stats.router)

    uploads_root = Path("uploads")
    uploads_root.mkdir(exist_ok=True)
    app.mount("/uploads", StaticFiles(directory=uploads_root), name="uploads")
    return app


app = create_app()

