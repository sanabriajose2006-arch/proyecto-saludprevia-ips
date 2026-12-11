from datetime import date

from app.infra.db import get_db
from app.services import eps_service
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


class ValidacionOut(BaseModel):
    autorizado: bool
    motivo: str


class AutorizacionPublicaOut(BaseModel):
    codigo: str
    eps_codigo: str
    especialidad: str
    estado: str
    vigente_hasta: date


@router.get("/health")
def health():
    return {"status": "ok", "service": "eps-auth-service"}


@router.get("/ready")
async def ready(db: AsyncSession = Depends(get_db)):
    await db.execute(text("SELECT 1"))
    return {"status": "ready"}


@router.get("/validaciones", response_model=ValidacionOut)
async def validar(
    documento: str,
    eps_codigo: str,
    especialidad: str = "Medicina General",
    autorizacion_codigo: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    return await eps_service.validar_afiliado_y_autorizacion(
        db,
        documento=documento,
        eps_codigo=eps_codigo,
        especialidad=especialidad,
        autorizacion_codigo=autorizacion_codigo,
    )


@router.get("/autorizaciones/{codigo}", response_model=AutorizacionPublicaOut)
async def obtener_autorizacion(codigo: str, db: AsyncSession = Depends(get_db)):
    row = await eps_service.consultar_autorizacion_publica(db, codigo)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Autorización no encontrada")
    return AutorizacionPublicaOut(
        codigo=row.codigo,
        eps_codigo=row.eps_codigo,
        especialidad=row.especialidad,
        estado=row.estado,
        vigente_hasta=row.vigente_hasta,
    )
