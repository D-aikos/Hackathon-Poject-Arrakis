from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    GEMINI_MODE: str = "mock"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.8-flash"
    GEMINI_TIMEOUT_SECONDS: int = 90
    GEMINI_MAX_RETRIES: int = 2
    GEMINI_MAX_EVIDENCE_RECORDS: int = 800
    MAX_UPLOAD_MB: int = 10
    MAX_ROWS_PER_FILE: int = 50000
    DATA_DIR: str = "./.data"
    CORS_ORIGINS: str = "*"
    LOG_LEVEL: str = "INFO"
    DEMO_MODE: bool = False

    model_config = SettingsConfigDict(
        env_file=(".env", "src/backend/.env", "../.env"),
        extra="ignore",
    )

settings = Settings()
