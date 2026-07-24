from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.core.config import get_settings
from app.core.database import init_db
from app.core.storage import ensure_uploads_dir, resolve_uploads_dir

settings = get_settings()
uploads_dir = ensure_uploads_dir(settings)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if settings.app_env in {"development", "test"}:
    app.mount(settings.static_uploads_url, StaticFiles(directory=resolve_uploads_dir(settings)), name="uploads")

app.include_router(api_router, prefix=settings.api_prefix)


@app.on_event("startup")
def on_startup() -> None:
    uploads_dir.mkdir(parents=True, exist_ok=True)
    init_db()
