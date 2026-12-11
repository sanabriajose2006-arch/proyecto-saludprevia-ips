from contextlib import asynccontextmanager

from app.api.routes import router
from app.config import settings
from app.infra.db import Base, SessionLocal, engine
from app.services.agenda_service import seed_initial_franjas
from app.telemetry import setup_telemetry
from fastapi import FastAPI
from sqlalchemy import text


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {settings.db_schema}"))
        await conn.run_sync(Base.metadata.create_all)
    async with SessionLocal() as db:
        await seed_initial_franjas(db)
    yield


app = FastAPI(title="agenda-service", version="1.0.0", lifespan=lifespan)
setup_telemetry(app, settings.service_name, settings.otel_exporter_otlp_endpoint, settings.log_level)
app.include_router(router)
