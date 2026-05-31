from pydantic_settings import BaseSettings
from pathlib import Path

ENV_PATH = Path(__file__).resolve().parent.parent.parent / ".env"


class Settings(BaseSettings):
    GEMINI_API_KEY: str
    FAISS_INDEX_PATH: str = "./faiss_index"
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    VECTOR_STORE_DIR: str = "./vector_store"
    DATA_DIR: str   = "./data"
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 50
    TOP_K_RESULTS: int          = 4
    SIMILARITY_THRESHOLD: float = 0.3
    DATABASE_URL: str = "sqlite:///./healthcare.db"

    class Config:
        env_file = ENV_PATH
        env_file_encoding = "utf-8"


settings = Settings()