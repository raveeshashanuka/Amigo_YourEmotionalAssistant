from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
import os

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True, extra="ignore")

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://user:pass@localhost/db"  # Override in .env

    # Auth0
    AUTH0_DOMAIN: str
    AUTH0_AUDIENCE: str
    AUTH0_ALGORITHMS: list[str] = ["RS256"]

    # Pinecone
    PINECONE_API_KEY: str
    PINECONE_INDEX_NAME: str = "users"

    # ElevenLabs
    ELEVENLABS_API_KEY: str

    # LangSmith
    LANGCHAIN_API_KEY: str
    LANGCHAIN_TRACING_V2: bool = True
    LANGCHAIN_PROJECT: str = "comm-platform"

    # OpenAI (for embeddings, agents)
    OPENAI_API_KEY: str

    # Mem0
    MEM0_API_KEY: str  # If using hosted, else local

    # App
    APP_NAME: str = "CommPlatform"
    DEBUG: bool = False
    SECRET_KEY: str = os.urandom(32).hex()

    # Hugging Face
    HF_TOKEN: str | None = None  # Optional for gated models
    USE_CUDA: bool = True  # Toggle for GPU

@lru_cache
def get_settings() -> Settings:
    return Settings()