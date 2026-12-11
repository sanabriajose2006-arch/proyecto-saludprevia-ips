from datetime import datetime

from app.domain.security import Identidad, identidad_actual
from app.infra.db import get_db
from app.services import agenda_service
from fastapi import APIRouter, Depends, HTTPException, Security, status
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


class FranjaOut(BaseModel):
    id: str
    sede_id: str
    especialidad: str
    profesional_nombre: str
    fecha_hora_inicio: datetime
    fecha_hora_fin: datetime
    disponible: bool


@router.get("/health")
@router.get("/health/live")
def health():
    return {"status": "ok", "service": "agenda-service"}


@router.get("/ready")
@router.get("/health/ready")
async def ready(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Base de datos no disponible: {type(exc).__name__}",
        )
    return {"status": "ready", "service": "agenda-service"}


@router.get("/cupos", response_model=list[FranjaOut])
async def buscar_cupos(
    sede_id: str | None = None,
    especialidad: str | None = None,
    _: Identidad = Security(identidad_actual, scopes=["agenda:leer"]),
    db: AsyncSession = Depends(get_db),
):
    return await agenda_service.listar_cupos(db, sede_id=sede_id, especialidad=especialidad)


@router.get("/cupos/{franja_id}", response_model=FranjaOut)
async def detalle_cupo(
    franja_id: str,
    _: Identidad = Security(identidad_actual, scopes=["agenda:leer"]),
    db: AsyncSession = Depends(get_db),
):
    cupo = await agenda_service.obtener_cupo(db, franja_id)
    if not cupo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Franja no encontrada")
    return cupo


@router.patch("/cupos/{franja_id}/reservar", response_model=FranjaOut)
async def reservar_cupo(
    franja_id: str,
    _: Identidad = Security(identidad_actual, scopes=["citas:escribir"]),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await agenda_service.reservar_cupo(db, franja_id)
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))


@router.get("/ocupacion")
async def ocupacion(
    sede_id: str | None = None,
    especialidad: str | None = None,
    _: Identidad = Security(identidad_actual, scopes=["agenda:leer"]),
    db: AsyncSession = Depends(get_db),
):
    return await agenda_service.obtener_ocupacion(db, sede_id=sede_id, especialidad=especialidad)
