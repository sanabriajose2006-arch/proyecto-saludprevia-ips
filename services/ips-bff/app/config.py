from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    service_name: str = "ips-bff"
    agenda_service_url: str = "http://agenda-service:8001"
    eps_service_url: str = ""
    citas_service_url: str = "http://citas-service:8003"
    otel_exporter_otlp_endpoint: str = ""
    log_level: str = "INFO"
    cb_failure_threshold: int = 3
    cb_recovery_timeout_seconds: int = 15
    http_timeout_seconds: float = 30.0
    http_connect_timeout_seconds: float = 15.0
    jwt_public_key: str = ""
    jwt_issuer: str = "https://auth.saludprevia.local/realms/saludprevia"
    jwt_audience: str = "saludprevia-api"


settings = Settings()
