import asyncio
from contextlib import asynccontextmanager

from app.api.routes import router
from app.config import settings
from app.infra.db import Base, engine
from app.services.worker import run_recordatorios_worker
from app.telemetry import setup_telemetry
from fastapi import FastAPI
from sqlalchemy import text


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {settings.db_schema}"))
        await conn.run_sync(Base.metadata.create_all)

    stop_event = asyncio.Event()
    task = asyncio.create_task(run_recordatorios_worker(stop_event)) if settings.redis_url else None
    yield
    if task:
        stop_event.set()
        task.cancel()


app = FastAPI(title="citas-service", version="1.0.0", lifespan=lifespan)
setup_telemetry(app, settings.service_name, settings.otel_exporter_otlp_endpoint, settings.log_level)
app.include_router(router)
