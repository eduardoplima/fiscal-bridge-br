from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.annotation.router import router as annotation_router
from app.config import get_settings
from app.dictionary.router import router as dictionary_router
from app.divergences.router import router as divergences_router
from app.overview.router import router as overview_router


def create_app() -> FastAPI:
    app = FastAPI(title="Fiscal Bridge BR", description="Local API over data/ and codebook/.", version="0.1.0")
    # No login: only this computer may call it, and only from the app's own page.
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
    app.add_middleware(
        CORSMiddleware,
        allow_origins=get_settings().cors_origins.split(","),
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(annotation_router)
    app.include_router(overview_router)
    app.include_router(dictionary_router)
    app.include_router(divergences_router)
    return app


app = create_app()
