from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = PROJECT_ROOT / "tickets.db"


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables or .env."""

    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_base_url: str = Field(default="https://api.openai.com/v1", alias="OPENAI_BASE_URL")
    openai_model: str = Field(default="gpt-4o-mini", alias="OPENAI_MODEL")
    embedding_model: str = Field(default="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", alias="EMBEDDING_MODEL")
    vector_store_path: str = Field(default="vector_store", alias="VECTOR_STORE_PATH")
    sqlite_url: str = Field(default=f"sqlite:///{DB_PATH.as_posix()}", alias="SQLITE_URL")

    model_config = SettingsConfigDict(env_file=PROJECT_ROOT / ".env", populate_by_name=True, extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
