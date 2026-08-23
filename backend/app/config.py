from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Vayudoot"
    app_tagline: str = "The Wind's Messenger"
    env: str = "production"
    cors_origins: str = "*"

    open_meteo_url: str = "https://api.open-meteo.com/v1"
    open_meteo_archive_url: str = "https://archive-api.open-meteo.com/v1"
    open_meteo_geocode_url: str = "https://geocoding-api.open-meteo.com/v1"
    open_meteo_air_url: str = "https://air-quality-api.open-meteo.com/v1"
    open_meteo_marine_url: str = "https://marine-api.open-meteo.com/v1"
    open_meteo_flood_url: str = "https://flood-api.open-meteo.com/v1"
    open_meteo_climate_url: str = "https://climate-api.open-meteo.com/v1"
    open_meteo_ensemble_url: str = "https://ensemble-api.open-meteo.com/v1"

    imd_api_base: str = "https://api.imd.gov.in/api/v1"
    imd_api_key: str = ""

    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"
    groq_api_key: str = ""

    database_url: str = "sqlite+aiosqlite:///./vayudoot.db"
    default_lat: float = 26.4499
    default_lon: float = 80.3319
    default_place: str = "Kanpur"
    default_state: str = "Uttar Pradesh"
    timezone: str = "Asia/Kolkata"
    cache_ttl_seconds: int = 180


@lru_cache
def get_settings() -> Settings:
    return Settings()
