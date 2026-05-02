"""DemandIQ application configuration."""
from pathlib import Path
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    app_name: str = "DemandIQ"
    debug: bool = False
    api_prefix: str = "/api/v1"
    frontend_url: str = "http://localhost:5173"

    # MySQL
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str = "root"
    mysql_password: str = "password"
    mysql_db: str = "demandiq"

    # JWT
    secret_key: str = "demandiq-secret-change-in-production-please"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 480  # 8 hours

    # Pagination
    default_page_size: int = 20
    max_page_size: int = 100

    # External API keys
    openweathermap_api_key: str = ""
    # LLM providers — set whichever key you have; first non-empty wins
    anthropic_api_key: str = ""     # Claude (claude-sonnet-4-6)
    openai_api_key: str = ""        # OpenAI (gpt-4o)
    google_api_key: str = ""        # Google Gemini (gemini-1.5-flash)

    @property
    def database_url(self) -> str:
        from urllib.parse import quote_plus
        password = quote_plus(self.mysql_password)
        return (
            f"mysql+pymysql://{self.mysql_user}:{password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_db}"
        )

    model_config = {
        "env_file": str(Path(__file__).resolve().parent.parent.parent / ".env"),
        "env_file_encoding": "utf-8",
        "case_sensitive": False,
    }


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
