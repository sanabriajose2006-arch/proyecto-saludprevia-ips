import asyncio
import json
import logging
import uuid
from datetime import datetime, timezone

import redis.asyncio as aioredis
from app.config import settings
from app.infra.db import AuditoriaEventoORM, EventoProcesadoORM, SessionLocal

logger = logging.getLogger("citas-worker")


async def run_recordatorios_worker(stop_event: asyncio.Event) -> None:
    redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    stream = settings.redis_stream_citas
    group = settings.redis_consumer_group
    try:
        await redis.xgroup_create(stream, group, id="0", mkstream=True)
    except Exception:
        pass

    while not stop_event.is_set():
        try:
            entries = await redis.xreadgroup(group, "worker-1", {stream: ">"}, count=10, block=2000)
            for _, messages in entries:
                for msg_id, fields in messages:
                    event_id = fields.get("event_id", msg_id)
                    cita_id = fields.get("cita_id", "")
                    trace_id = fields.get("trace_id", "0" * 32)
                    async with SessionLocal() as db:
                        ya = await db.get(EventoProcesadoORM, event_id)
                        if not ya:
                            db.add(
                                EventoProcesadoORM(
                                    event_id=event_id,
                                    consumidor="recordatorios-worker",
                                    procesado_en=datetime.now(timezone.utc),
                                )
                            )
                            db.add(
                                AuditoriaEventoORM(
                                    id=f"AUD-{uuid.uuid4().hex[:12]}",
                                    entidad="Cita",
                                    entidad_id=cita_id,
                                    accion="RECORDATORIO_PROGRAMADO",
                                    actor="recordatorios-worker",
                                    trace_id=trace_id,
                                    detalle_json=json.dumps({"event_id": event_id}),
                                    creado_en=datetime.now(timezone.utc),
                                )
                            )
                            await db.commit()
                            logger.info(f"Recordatorio programado para cita {cita_id} (event_id={event_id})")
                    await redis.xack(stream, group, msg_id)
        except asyncio.CancelledError:
            break
        except Exception as exc:
            logger.warning(f"Error en worker Redis Streams: {exc}")
            await asyncio.sleep(2)
    await redis.aclose()
