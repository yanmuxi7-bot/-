from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.routers import analysis, health, images, ocr, projects, prompts, tags


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)
    Path(settings.local_storage_path).mkdir(parents=True, exist_ok=True)

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
    )

    app.include_router(health.router)
    app.include_router(projects.router)
    app.include_router(images.router)
    app.include_router(ocr.router)
    app.include_router(analysis.router)
    app.include_router(prompts.router)
    app.include_router(tags.router)
    app.mount("/static", StaticFiles(directory=settings.local_storage_path), name="static")

    return app


app = create_app()
