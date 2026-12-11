from datetime import datetime, timedelta, timezone

from app.domain.models import FranjaCupoDomain, calcular_resumen_ocupacion
from app.infra.db import FranjaCupoORM
from opentelemetry import trace
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

tracer = trace.get_tracer("agenda-service")


def _to_domain(row: FranjaCupoORM) -> FranjaCupoDomain:
    return FranjaCupoDomain(
        id=row.id,
        sede_id=row.sede_id,
        especialidad=row.especialidad,
        profesional_nombre=row.profesional_nombre,
        fecha_hora_inicio=row.fecha_hora_inicio,
        fecha_hora_fin=row.fecha_hora_fin,
        disponible=row.disponible,
    )


async def listar_cupos(
    db: AsyncSession, sede_id: str | None = None, especialidad: str | None = None, solo_disponibles: bool = True
) -> list[FranjaCupoDomain]:
    with tracer.start_as_current_span("agenda.buscar_cupos") as span:
        if sede_id:
            span.set_attribute("agenda.sede_id", sede_id)
        if especialidad:
            span.set_attribute("agenda.especialidad", especialidad)
        stmt = select(FranjaCupoORM)
        if sede_id:
            stmt = stmt.where(FranjaCupoORM.sede_id == sede_id)
        if especialidad:
            stmt = stmt.where(FranjaCupoORM.especialidad == especialidad)
        if solo_disponibles:
            stmt = stmt.where(FranjaCupoORM.disponible.is_(True))
        stmt = stmt.order_by(FranjaCupoORM.fecha_hora_inicio.asc())
        rows = (await db.execute(stmt)).scalars().all()
        return [_to_domain(r) for r in rows]


async def obtener_cupo(db: AsyncSession, franja_id: str) -> FranjaCupoDomain | None:
    row = await db.get(FranjaCupoORM, franja_id)
    return _to_domain(row) if row else None


async def reservar_cupo(db: AsyncSession, franja_id: str) -> FranjaCupoDomain:
    with tracer.start_as_current_span("agenda.reservar_cupo") as span:
        span.set_attribute("agenda.franja_id", franja_id)
        row = await db.get(FranjaCupoORM, franja_id)
        if not row:
            raise LookupError(f"Franja {franja_id} no encontrada")
        dom = _to_domain(row)
        dom.reservar()
        row.disponible = dom.disponible
        await db.commit()
        await db.refresh(row)
        return _to_domain(row)


async def obtener_ocupacion(db: AsyncSession, sede_id: str | None = None, especialidad: str | None = None) -> dict:
    franjas = await listar_cupos(db, sede_id=sede_id, especialidad=especialidad, solo_disponibles=False)
    resumen = calcular_resumen_ocupacion(franjas)
    resumen["fecha_consulta"] = datetime.now(timezone.utc).isoformat()
    return resumen


async def seed_initial_franjas(db: AsyncSession) -> int:
    existing = (await db.execute(select(FranjaCupoORM.id).limit(1))).first()
    if existing:
        return 0
    base = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0) + timedelta(days=1)
    samples = [
        FranjaCupoORM(
            id="FR-BOG-001",
            sede_id="bogota-norte",
            especialidad="Medicina General",
            profesional_nombre="Dra. Laura Martínez",
            fecha_hora_inicio=base,
            fecha_hora_fin=base + timedelta(minutes=30),
            disponible=True,
        ),
        FranjaCupoORM(
            id="FR-BOG-002",
            sede_id="bogota-norte",
            especialidad="Medicina General",
            profesional_nombre="Dra. Laura Martínez",
            fecha_hora_inicio=base + timedelta(minutes=30),
            fecha_hora_fin=base + timedelta(minutes=60),
            disponible=True,
        ),
        FranjaCupoORM(
            id="FR-SOA-001",
            sede_id="soacha",
            especialidad="Pediatría",
            profesional_nombre="Dr. Andrés Rojas",
            fecha_hora_inicio=base + timedelta(hours=1),
            fecha_hora_fin=base + timedelta(hours=1, minutes=30),
            disponible=True,
        ),
    ]
    db.add_all(samples)
    await db.commit()
    return len(samples)
