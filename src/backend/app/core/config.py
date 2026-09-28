from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    BOB_MODE: str = "mock"
    BOB_API_URL: str = ""
    BOB_API_KEY: str = ""
    BOB_MODEL: str = ""
    BOB_TIMEOUT_SECONDS: int = 90
    BOB_MAX_RETRIES: int = 2
    BOB_MAX_EVIDENCE_RECORDS: int = 800
    MAX_UPLOAD_MB: int = 10
    MAX_ROWS_PER_FILE: int = 50000
    DATA_DIR: str = "./.data"
    CORS_ORIGINS: str = "*"
    LOG_LEVEL: str = "INFO"
    DEMO_MODE: bool = False

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()
