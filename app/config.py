from functools import lru_cache
from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_env: str = "development"
    catalog_path: str = "app/data/skills_catalog.json"
    log_level: str = "INFO"
    semantic_enabled: bool = False
    semantic_threshold: float = Field(0.55, ge=0, le=1)
    semantic_margin: float = Field(0.10, ge=0, le=2)
    embedding_cache_dir: str | None = None
    service_api_key: SecretStr | None = None
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @model_validator(mode="after")
    def require_key(self):
        key = self.service_api_key.get_secret_value() if self.service_api_key else ""
        if self.app_env.lower() not in {"development", "test"} and len(key) < 32:
            raise ValueError("Non-development environments require a service key of at least 32 characters")
        return self

@lru_cache
def get_settings() -> Settings:
    return Settings()
