from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes import health, ratings
from .core.config import settings
from .core.logging import setup_logging
from .etl.etl_runner import ensure_initialized_and_seeded

setup_logging()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize schema, seed rating master, and load raw feeds on first startup."""
    await ensure_initialized_and_seeded()
    yield


def create_app() -> FastAPI:
    """Construct and configure the FastAPI application instance."""
    application = FastAPI(
        title=settings.APP_NAME,
        description="Production-grade API for managing credit rating history (SCD Type-2)",
        version=settings.APP_VERSION,
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(health.router, prefix="/api")
    application.include_router(ratings.router, prefix="/api")

    @application.get("/", tags=["root"])
    async def root():
        return {
            "message": f"{settings.APP_NAME} is live",
            "version": settings.APP_VERSION,
            "docs": "/docs",
            "health": "/api/health",
        }

    return application


app = create_app()

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False)
