from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    service_name: str = "citas-service"
    database_url: str = "postgresql+asyncpg://saludprevia:saludprevia_dev_pwd@postgres:5432/saludprevia_db"
    db_schema: str = "citas"
    redis_url: str = "redis://redis:6379/0"
    redis_stream_citas: str = "stream:citas"
    redis_consumer_group: str = "citas-cg"
    otel_exporter_otlp_endpoint: str = "http://otel-collector:4317"
    log_level: str = "INFO"


settings = Settings()
