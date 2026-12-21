from fastapi import FastAPI

from app.api.routes import router
from app.config import get_settings
from app.services.skill_normalizer import SkillNormalizer


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="S2S Bridge - Student AI", version="0.1.0")
    app.state.normalizer = SkillNormalizer(settings.catalog_path)
    app.include_router(router)
    return app


app = create_app()
