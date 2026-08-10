
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # ---- Project ----
    PROJECT_NAME: str = "FoodExpress Pro"
    API_V1_PREFIX: str = "/api/v1"

    # ---- Security ----
    SECRET_KEY: str = "dev-only-secret-change-me"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ---- CORS ----
    FRONTEND_ORIGIN: str = "http://localhost:5173"

    # ---- Ollama ----
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen3:4b"

    # ---- Frontend URL (used to build email verification / reset links) ----
    FRONTEND_URL: str = "http://localhost:5173"

    # ---- Platform financial defaults (overridable at runtime via System Settings module) ----
    DEFAULT_TAX_PERCENT: float = 5.0
    DEFAULT_DELIVERY_BASE_FEE: float = 25.0
    DEFAULT_DELIVERY_PER_KM_FEE: float = 6.0

    @property
    def cors_origins(self) -> List[str]:
        return [self.FRONTEND_ORIGIN, "http://localhost:5173", "http://127.0.0.1:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
