from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./complaints.db"
    groq_api_key: str | None = None
    groq_model: str = "gemma2-9b-it"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
