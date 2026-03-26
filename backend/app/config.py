from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    PORT: int = 3001
    NODE_ENV: str = "development"

    JWT_SECRET: str = "changeme"
    JWT_EXPIRES_IN: int = 7  # days

    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "taskmanager_db"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "yourpassword"

    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379

    CORS_ORIGIN: str = "http://localhost:5173"

    @property
    def database_url(self) -> str:
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
