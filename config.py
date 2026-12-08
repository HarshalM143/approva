from functools import lru_cache
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    secret_key: str = "replace-this-with-a-long-random-secret-before-deploying"
    database_url: str = "sqlite:///./approva.db"
    access_token_minutes: int = 30
    cors_origins: str = "http://localhost:5173"
    docs_enabled: bool = True

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @field_validator("access_token_minutes")
    @classmethod
    def valid_token_ttl(cls, val: int) -> int:
        if not 5 <= val <= 1440:
            raise ValueError("ACCESS_TOKEN_MINUTES must be between 5 and 1440")
        return val

    @property
    def allowed_origins(self) -> list[str]:
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

    def validate_runtime(self) -> None:
        if self.app_env.lower() == "production":
            weak = {"replace-this-with-a-long-random-secret-before-deploying", "secret", "changeme"}
            if (self.secret_key in weak or len(self.secret_key) < 32
                    or "GENERATE_" in self.secret_key or "replace-this" in self.secret_key.lower()):
                raise RuntimeError("Set a unique random SECRET_KEY of at least 32 characters in production")


@lru_cache
def get_settings() -> Settings:
    return Settings()
