from pathlib import Path

from app.core.config import Settings


def get_backend_root() -> Path:
    return Path(__file__).resolve().parents[2]


def resolve_uploads_dir(settings: Settings) -> Path:
    uploads_dir = Path(settings.uploads_dir)
    if uploads_dir.is_absolute():
        return uploads_dir
    return (get_backend_root() / uploads_dir).resolve()


def ensure_uploads_dir(settings: Settings) -> Path:
    uploads_dir = resolve_uploads_dir(settings)
    uploads_dir.mkdir(parents=True, exist_ok=True)
    return uploads_dir


def build_upload_url(settings: Settings, storage_path: str) -> str:
    base = settings.static_uploads_url.rstrip("/") or "/uploads"
    normalized_path = storage_path.lstrip("/")
    return f"{base}/{normalized_path}"

