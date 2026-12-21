from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.api.routes import router
from app.config import Settings, get_settings
from app.services.skill_normalizer import SkillNormalizer

def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(title="S2S Bridge - Student AI", version="0.2.0")
    app.state.settings = settings
    app.state.normalizer = SkillNormalizer(settings.catalog_path,
        semantic=settings.semantic_enabled, threshold=settings.semantic_threshold,
        margin=settings.semantic_margin, cache_dir=settings.embedding_cache_dir)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, exc: RequestValidationError):
        return JSONResponse(status_code=422, content={"detail": "Invalid request"})

    @app.exception_handler(Exception)
    async def unexpected_error(request: Request, exc: Exception):
        return JSONResponse(status_code=500, content={"detail": "Internal service error"})

    app.include_router(router)
    return app

app = create_app()
