from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    service_name: str = "ips-bff"
    agenda_service_url: str = "http://agenda-service:8001"
    eps_service_url: str = "http://eps-auth-service:8002"
    citas_service_url: str = "http://citas-service:8003"
    otel_exporter_otlp_endpoint: str = "http://otel-collector:4317"
    log_level: str = "INFO"
    cb_failure_threshold: int = 3
    cb_recovery_timeout_seconds: int = 15
    http_timeout_seconds: float = 2.0


settings = Settings()
