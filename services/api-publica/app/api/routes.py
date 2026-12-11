import logging

import httpx
from app.config import settings
from app.domain.security import require_scope
from fastapi import APIRouter, Depends, HTTPException, status

logger = logging.getLogger("api-publica")
router = APIRouter(prefix="/v1")


@router.get("/ocupacion")
async def consultar_ocupacion(
    sede_id: str | None = None,
    especialidad: str | None = None,
    token: dict = Depends(require_scope("agenda:read")),
):
    logger.info(f"Consulta ocupacion por cliente={token.get('azp', 'desconocido')}")
    params = {}
    if sede_id:
        params["sede_id"] = sede_id
    if especialidad:
        params["especialidad"] = especialidad
    async with httpx.AsyncClient(timeout=2.0) as client:
        resp = await client.get(f"{settings.agenda_service_url}/ocupacion", params=params)
        resp.raise_for_status()
        return resp.json()


@router.get("/autorizaciones/{codigo}")
async def consultar_autorizacion(
    codigo: str,
    token: dict = Depends(require_scope("eps:read")),
):
    logger.info(f"Consulta autorizacion={codigo} por cliente={token.get('azp', 'desconocido')}")
    async with httpx.AsyncClient(timeout=2.0) as client:
        resp = await client.get(f"{settings.eps_service_url}/autorizaciones/{codigo}")
        if resp.status_code == 404:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Autorización no encontrada")
        resp.raise_for_status()
        return resp.json()
