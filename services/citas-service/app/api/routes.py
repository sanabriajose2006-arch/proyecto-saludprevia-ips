from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
from app.infra.db import AuditoriaEventoORM, CitaORM, get_db
from app.infra.events import redis_client
from app.services import citas_service

router = APIRouter()


class CrearCitaIn(BaseModel):
    franja_id: str
    afiliado_documento: str
    eps_codigo: str
    autorizacion_codigo: str | None = None


class CitaOut(BaseModel):
    id: str
    franja_id: str
    afiliado_documento: str
    eps_codigo: str
    autorizacion_codigo: str | None
    estado: str
    creada_en: datetime


@router.get("/health")
def health():
    return {"status": "ok", "service": "citas-service"}


@router.get("/ready")
async def ready(db: AsyncSession = Depends(get_db)):
    await db.execute(text("SELECT 1"))
    await redis_client.ping()
    return {"status": "ready"}


@router.post("/citas", response_model=CitaOut, status_code=status.HTTP_201_CREATED)
async def crear_cita_endpoint(body: CrearCitaIn, db: AsyncSession = Depends(get_db)):
    try:
        return await citas_service.crear_cita(
            db,
            franja_id=body.franja_id,
            afiliado_documento=body.afiliado_documento,
            eps_codigo=body.eps_codigo,
            autorizacion_codigo=body.autorizacion_codigo,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))


@router.get("/citas/{cita_id}", response_model=CitaOut)
async def obtener_cita(cita_id: str, db: AsyncSession = Depends(get_db)):
    row = await db.get(CitaORM, cita_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cita no encontrada")
    return row


@router.get("/citas/{cita_id}/auditoria")
async def auditoria_cita(cita_id: str, db: AsyncSession = Depends(get_db)):
    rows = (
        await db.execute(select(AuditoriaEventoORM).where(AuditoriaEventoORM.entidad_id == cita_id))
    ).scalars().all()
    return [{"id": r.id, "accion": r.accion, "trace_id": r.trace_id, "creado_en": r.creado_en} for r in rows]
