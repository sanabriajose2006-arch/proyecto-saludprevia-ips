from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    service_name: str = "api-publica"
    agenda_service_url: str = "http://agenda-service:8001"
    eps_service_url: str = "http://eps-auth-service:8002"
    keycloak_issuer: str = "http://localhost:8081/realms/saludprevia"
    keycloak_jwks_url: str = "http://keycloak:8080/realms/saludprevia/protocol/openid-connect/certs"
    keycloak_audience: str = "account"
    otel_exporter_otlp_endpoint: str = "http://otel-collector:4317"
    log_level: str = "INFO"


settings = Settings()
