from contextlib import asynccontextmanager

from app.api.routes import router
from app.config import settings
from app.infra.db import SessionLocal
from app.services.eps_service import seed_initial_eps
from app.telemetry import setup_telemetry
from fastapi import FastAPI


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with SessionLocal() as db:
        await seed_initial_eps(db)
    yield


app = FastAPI(title="eps-auth-service", version="1.0.0", lifespan=lifespan)
setup_telemetry(app, settings.service_name, settings.otel_exporter_otlp_endpoint, settings.log_level)
app.include_router(router)
