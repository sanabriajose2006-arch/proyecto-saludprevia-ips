from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    service_name: str = "agenda-service"
    database_url: str = "postgresql+asyncpg://saludprevia:saludprevia_dev_pwd@postgres:5432/saludprevia_db"
    db_schema: str = "agenda"
    otel_exporter_otlp_endpoint: str = ""
    log_level: str = "INFO"
    jwt_public_key: str = ""
    jwt_issuer: str = "https://auth.saludprevia.local/realms/saludprevia"
    jwt_audience: str = "saludprevia-api"


settings = Settings()
