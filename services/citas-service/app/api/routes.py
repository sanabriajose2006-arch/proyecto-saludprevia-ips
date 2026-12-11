from datetime import datetime

from app.domain.security import Identidad, identidad_actual
from app.infra.db import AuditoriaEventoORM, get_db
from app.infra.events import redis_client
from app.services import citas_service
from fastapi import APIRouter, Depends, HTTPException, Security, status
from pydantic import BaseModel
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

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
    usuario_sub: str
    estado: str
    creada_en: datetime


@router.get("/health")
@router.get("/health/live")
def health():
    return {"status": "ok", "service": "citas-service"}


@router.get("/ready")
@router.get("/health/ready")
async def ready(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(text("SELECT 1"))
        if redis_client:
            await redis_client.ping()
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Dependencia no disponible: {type(exc).__name__}",
        )
    return {"status": "ready", "service": "citas-service"}


@router.post("/citas", response_model=CitaOut, status_code=status.HTTP_201_CREATED)
async def crear_cita_endpoint(
    body: CrearCitaIn,
    identidad: Identidad = Security(identidad_actual, scopes=["citas:escribir"]),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await citas_service.crear_cita(
            db,
            franja_id=body.franja_id,
            afiliado_documento=body.afiliado_documento,
            eps_codigo=body.eps_codigo,
            autorizacion_codigo=body.autorizacion_codigo,
            usuario_sub=identidad.sub,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))


@router.get("/citas/{cita_id}", response_model=CitaOut)
async def obtener_cita(
    cita_id: str,
    identidad: Identidad = Security(identidad_actual, scopes=["citas:leer"]),
    db: AsyncSession = Depends(get_db),
):
    row = await citas_service.obtener_cita_propia(db, cita_id, identidad.sub)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cita no encontrada")
    return row


@router.delete("/citas/{cita_id}", response_model=CitaOut)
async def cancelar_cita(
    cita_id: str,
    identidad: Identidad = Security(identidad_actual, scopes=["citas:escribir"]),
    db: AsyncSession = Depends(get_db),
):
    try:
        row = await citas_service.cancelar_cita_propia(db, cita_id, identidad.sub)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cita no encontrada")
    return row


@router.get("/citas/{cita_id}/auditoria")
async def auditoria_cita(
    cita_id: str,
    identidad: Identidad = Security(identidad_actual, scopes=["citas:leer"]),
    db: AsyncSession = Depends(get_db),
):
    propia = await citas_service.obtener_cita_propia(db, cita_id, identidad.sub)
    if not propia:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cita no encontrada")
    rows = (
        await db.execute(select(AuditoriaEventoORM).where(AuditoriaEventoORM.entidad_id == cita_id))
    ).scalars().all()
    return [{"id": r.id, "accion": r.accion, "trace_id": r.trace_id, "creado_en": r.creado_en} for r in rows]
