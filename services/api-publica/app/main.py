from app.api.routes import router
from app.config import settings
from app.telemetry import setup_telemetry
from fastapi import FastAPI

app = FastAPI(title="api-publica", version="1.0.0")
setup_telemetry(app, settings.service_name, settings.otel_exporter_otlp_endpoint, settings.log_level)
app.include_router(router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "api-publica"}


@app.get("/ready")
def ready():
    return {"status": "ready"}
