from fastapi import FastAPI
from app.api.routes import router
from app.config import settings
from app.services.orchestrator import eps_cb
from app.telemetry import setup_telemetry

app = FastAPI(title="ips-bff", version="1.0.0")
setup_telemetry(app, settings.service_name, settings.otel_exporter_otlp_endpoint, settings.log_level)
app.include_router(router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "ips-bff", "eps_circuit_breaker": eps_cb.state}


@app.get("/ready")
def ready():
    return {"status": "ready"}
