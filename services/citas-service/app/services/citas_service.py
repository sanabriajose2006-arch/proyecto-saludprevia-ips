import json
import uuid
from datetime import datetime, timezone

from app.domain.models import CitaDomain
from app.infra.db import AuditoriaEventoORM, CitaORM
from app.infra.events import publish_cita_creada
from opentelemetry import trace
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

tracer = trace.get_tracer("citas-service")


async def crear_cita(
    db: AsyncSession,
    franja_id: str,
    afiliado_documento: str,
    eps_codigo: str,
    autorizacion_codigo: str | None = None,
    usuario_sub: str = "sistema",
) -> CitaDomain:
    with tracer.start_as_current_span("citas.persistir_reserva") as span:
        span.set_attribute("citas.franja_id", franja_id)
        span.set_attribute("citas.eps_codigo", eps_codigo)
        cita = CitaDomain.crear(franja_id, afiliado_documento, eps_codigo, autorizacion_codigo, usuario_sub)
        ctx = trace.get_current_span().get_span_context()
        trace_id = format(ctx.trace_id, "032x") if ctx and ctx.is_valid else "0" * 32

        row = CitaORM(
            id=cita.id,
            franja_id=cita.franja_id,
            afiliado_documento=cita.afiliado_documento,
            eps_codigo=cita.eps_codigo,
            autorizacion_codigo=cita.autorizacion_codigo,
            usuario_sub=cita.usuario_sub,
            estado=cita.estado,
            creada_en=cita.creada_en,
        )
        audit = AuditoriaEventoORM(
            id=f"AUD-{uuid.uuid4().hex[:12]}",
            entidad="Cita",
            entidad_id=cita.id,
            accion="CITA_CREADA",
            actor=usuario_sub,
            trace_id=trace_id,
            detalle_json=json.dumps({"franja_id": franja_id, "eps": eps_codigo}),
            creado_en=datetime.now(timezone.utc),
        )
        db.add_all([row, audit])
        try:
            await db.commit()
        except IntegrityError as exc:
            await db.rollback()
            raise ValueError(f"Ya existe una cita activa para la franja {franja_id}") from exc

        await publish_cita_creada(cita.id, franja_id, afiliado_documento)
        return cita


async def obtener_cita_propia(db: AsyncSession, cita_id: str, usuario_sub: str) -> CitaORM | None:
    row = (
        await db.execute(
            select(CitaORM).where(CitaORM.id == cita_id, CitaORM.usuario_sub == usuario_sub)
        )
    ).scalar_one_or_none()
    return row


async def cancelar_cita_propia(db: AsyncSession, cita_id: str, usuario_sub: str) -> CitaORM | None:
    row = await obtener_cita_propia(db, cita_id, usuario_sub)
    if not row:
        return None
    if row.estado == "CANCELADA":
        raise ValueError("La cita ya se encuentra cancelada")
    row.estado = "CANCELADA"
    ctx = trace.get_current_span().get_span_context()
    trace_id = format(ctx.trace_id, "032x") if ctx and ctx.is_valid else "0" * 32
    db.add(
        AuditoriaEventoORM(
            id=f"AUD-{uuid.uuid4().hex[:12]}",
            entidad="Cita",
            entidad_id=row.id,
            accion="CITA_CANCELADA",
            actor=usuario_sub,
            trace_id=trace_id,
            detalle_json=json.dumps({"franja_id": row.franja_id}),
            creado_en=datetime.now(timezone.utc),
        )
    )
    await db.commit()
    await db.refresh(row)
    return row
