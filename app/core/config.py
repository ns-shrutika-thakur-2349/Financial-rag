from pydantic_settings import BaseSettings


class Settings(BaseSettings):

    APP_NAME: str
    APP_VERSION: str

    DEBUG: bool

    HOST: str
    PORT: int

    GROQ_API_KEY: str

    CHROMA_DB_PATH: str

    EMBEDDING_MODEL: str
    RERANKER_MODEL: str

    LOG_LEVEL: str

    class Config:
        env_file = ".env"


settings = Settings()