"""
Application configuration loaded from environment variables using pydantic-settings.
All required variables are validated at startup — missing values cause immediate failure.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Supabase
    supabase_url: str
    supabase_anon_key: str
    supabase_service_key: str

    # Google Maps
    google_maps_api_key: str

    # GitHub Models
    github_token: str
    github_model: str = "gpt-4o"

    # Resend
    resend_api_key: str
    from_email: str

    # App
    cors_origins: str = "http://localhost:3000"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]


settings = Settings()  # type: ignore[call-arg]
