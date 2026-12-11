from fastapi import FastAPI
from app.api.routes import router
from app.config import settings
from app.services.orchestrator import citas_cb, eps_cb
from app.telemetry import setup_telemetry

app = FastAPI(title="ips-bff — SaludPrevia IPS", version="1.0.0")
setup_telemetry(app, settings.service_name, settings.otel_exporter_otlp_endpoint, settings.log_level)
app.include_router(router)


@app.get("/health")
@app.get("/health/live")
def health():
    return {
        "status": "ok",
        "service": "ips-bff",
        "citas_circuit_breaker": citas_cb.state,
        "eps_circuit_breaker": eps_cb.state,
    }


@app.get("/ready")
@app.get("/health/ready")
def ready():
    return {"status": "ready", "service": "ips-bff"}
