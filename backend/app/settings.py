from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
from typing import Optional

class Settings(BaseSettings):
    # OpenAI
    openai_api_key: str
    openai_base_url: str = "https://api.openai.com/v1"
    openai_chat_model: str = "gpt-4o-mini"
    openai_embed_model: str = "text-embedding-3-small"

    # Storage
    sqlite_url: str = "sqlite:///./data/app.db"

    qdrant_url: str = "http://localhost:6333"

    # Logging
    log_level: str = "INFO"

    # Circuit breaker
    openai_cb_max_failures: int = 5
    openai_cb_reset_seconds: int = 60

    # Retrieval
    retrieval_top_k: int = 6
    retrieval_score_threshold: float = 0.5

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)

    @field_validator("retrieval_score_threshold")
    @classmethod
    def validate_threshold(cls, v):
        if not 0 <= v <= 1:
            raise ValueError("retrieval_score_threshold must be in [0,1]")
        return v

settings = Settings()