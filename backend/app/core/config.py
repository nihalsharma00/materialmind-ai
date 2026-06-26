"""
MaterialMind AI - Core Configuration
Centralized settings loaded from environment variables with sane local defaults.
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from functools import lru_cache

BASE_DIR = Path(__file__).resolve().parent.parent.parent  # backend/


class Settings(BaseSettings):
    APP_NAME: str = "MaterialMind AI"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

    # CORS
    ALLOWED_ORIGINS: str = os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"
    )

    # Database (SQLite - file based, free, zero infra cost)
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{BASE_DIR / 'app' / 'db' / 'materialmind.db'}"
    )

    # ChromaDB persistent vector store directory
    CHROMA_DIR: str = os.getenv(
        "CHROMA_DIR",
        str(BASE_DIR / "app" / "db" / "chroma_store")
    )
    CHROMA_COLLECTION_NAME: str = "materials_knowledge"

    # Ollama (local LLM, free, no API key required)
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3")
    OLLAMA_EMBED_MODEL: str = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
    OLLAMA_TIMEOUT_SECONDS: int = int(os.getenv("OLLAMA_TIMEOUT_SECONDS", "60"))

    # Feature flag: if Ollama is unreachable (e.g. on Render free tier with no
    # local model server), the AI service gracefully degrades to a
    # rule-based / template response engine instead of hard-failing.
    AI_FALLBACK_ENABLED: bool = True

    # Seed data
    MATERIALS_SEED_FILE: str = str(BASE_DIR / "app" / "data" / "materials_seed.json")

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
