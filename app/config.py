import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    database_url: str
    secret_key: str
    app_env: str = "local"
    log_level: str = "INFO"
    session_cookie_name: str = "fastapi_board_session"
    session_max_age: int = 60 * 60 * 24

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

def get_settings() -> Settings:
    database_url = os.getenv("DATABASE_URL")
    secret_key = os.getenv("SECRET_KEY")
    app_env = os.getenv("APP_ENV", "local")
    log_level = os.getenv("LOG_LEVEL", "INFO")

    if database_url is None:
        raise ValueError("DATABASE_URL environment variable is not set.")

    if secret_key is None:
        raise ValueError("SECRET_KEY environment variable is not set.")
    
    return Settings(
        database_url=database_url,
        secret_key=secret_key,
        app_env=app_env,
        log_level=log_level
    )

settings = get_settings()