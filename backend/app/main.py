"""FastAPI application entry point."""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.app.config import Settings, load_settings
from backend.app.routes import jobs, opportunities
from core.storage import Storage


def create_app(*, settings: Settings | None = None, storage_factory=Storage) -> FastAPI:
    configured = settings if settings is not None else load_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.storage = storage_factory()
        app.state.settings = configured
        try:
            yield
        finally:
            app.state.storage.close()

    application = FastAPI(title="Opportunity Radar", version="1.0.0", lifespan=lifespan)
    application.include_router(opportunities.router)
    application.include_router(jobs.router)

    @application.get("/api/health", tags=["health"])
    def health():
        return {"status": "ok"}

    return application


app = create_app()
