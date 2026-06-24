from pathlib import Path
from uuid import uuid4


def ensure_dirs(*paths: str) -> None:
    for path in paths:
        Path(path).mkdir(parents=True, exist_ok=True)


def safe_upload_name(original_filename: str | None, suffix: str = ".jpg") -> str:
    original_suffix = Path(original_filename or "").suffix
    extension = original_suffix if original_suffix else suffix
    return f"{uuid4().hex}{extension.lower()}"

