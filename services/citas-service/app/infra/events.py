import json
import uuid

import redis.asyncio as aioredis
from app.config import settings
from opentelemetry import trace

redis_client = aioredis.from_url(settings.redis_url, decode_responses=True) if settings.redis_url else None


async def publish_cita_creada(cita_id: str, franja_id: str, documento: str) -> str | None:
    if not redis_client:
        return None
    span = trace.get_current_span()
    ctx = span.get_span_context() if span else None
    trace_id = format(ctx.trace_id, "032x") if ctx and ctx.is_valid else "0" * 32
    event_id = f"EVT-{uuid.uuid4().hex[:12]}"
    payload = {
        "event_id": event_id,
        "tipo": "cita.creada",
        "cita_id": cita_id,
        "franja_id": franja_id,
        "documento": documento,
        "trace_id": trace_id,
        "data": json.dumps({"cita_id": cita_id, "franja_id": franja_id}),
    }
    await redis_client.xadd(settings.redis_stream_citas, payload)
    return event_id
