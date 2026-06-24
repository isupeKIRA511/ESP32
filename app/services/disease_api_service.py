import json
from pathlib import Path

import requests

from app.config import settings


def analyze_image(image_path: str) -> dict:
    if not settings.enable_external_disease_api:
        return {
            "ok": False,
            "skipped": True,
            "provider": "external_api_disabled",
            "message": "External disease API is disabled. Detection and alert were saved locally.",
        }
    if not settings.external_disease_api_url:
        return {
            "ok": False,
            "skipped": True,
            "provider": "external_api_not_configured",
            "message": "External disease API URL is not configured.",
        }
    try:
        headers = {}
        if settings.external_disease_api_key:
            headers["Authorization"] = f"Bearer {settings.external_disease_api_key}"
        with Path(image_path.lstrip("/")).open("rb") as image_file:
            response = requests.post(
                settings.external_disease_api_url,
                headers=headers,
                files={"image": image_file},
                timeout=15,
            )
        response.raise_for_status()
        try:
            payload = response.json()
        except ValueError:
            payload = {"raw": response.text}
        return {"ok": True, "provider": "external_disease_api", "payload": payload}
    except Exception as exc:
        return {
            "ok": False,
            "provider": "external_disease_api",
            "message": f"External disease API unreachable: {exc}",
        }


def report_fields(result: dict) -> dict:
    payload = result.get("payload") or {}
    if result.get("ok"):
        return {
            "possible_disease_name": payload.get("disease") or payload.get("name") or "External analysis completed",
            "symptoms": payload.get("symptoms"),
            "severity": payload.get("severity"),
            "recommended_action": payload.get("recommended_action") or payload.get("recommendation"),
            "external_confidence": payload.get("confidence"),
            "external_api_provider": result.get("provider"),
            "external_api_response_json": json.dumps(payload),
        }
    return {
        "possible_disease_name": None,
        "symptoms": None,
        "severity": None,
        "recommended_action": result.get("message", "External disease API unavailable"),
        "external_confidence": None,
        "external_api_provider": result.get("provider"),
        "external_api_response_json": json.dumps(result),
    }

