import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.routes import router
from app.config import settings
from app.services.worker import run_recordatorios_worker
from app.telemetry import setup_telemetry


@asynccontextmanager
async def lifespan(app: FastAPI):
    stop_event = asyncio.Event()
    task = asyncio.create_task(run_recordatorios_worker(stop_event))
    yield
    stop_event.set()
    task.cancel()


app = FastAPI(title="citas-service", version="1.0.0", lifespan=lifespan)
setup_telemetry(app, settings.service_name, settings.otel_exporter_otlp_endpoint, settings.log_level)
app.include_router(router)
