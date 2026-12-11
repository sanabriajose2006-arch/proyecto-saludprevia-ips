from app.domain.resilience import CircuitOpenError
from app.domain.security import Identidad, identidad_actual
from app.services import orchestrator
from fastapi import APIRouter, HTTPException, Request, Security, status
from pydantic import BaseModel

router = APIRouter()


class AgendarIn(BaseModel):
    franja_id: str
    afiliado_documento: str
    eps_codigo: str
    autorizacion_codigo: str | None = None


@router.get("/v1/cupos")
@router.get("/bff/v1/cupos")
async def get_cupos(
    request: Request,
    sede_id: str | None = None,
    especialidad: str | None = None,
    _: Identidad = Security(identidad_actual, scopes=["agenda:leer"]),
):
    auth = request.headers.get("Authorization", "")
    return await orchestrator.buscar_cupos_disponibles(auth, sede_id=sede_id, especialidad=especialidad)


@router.post("/v1/citas", status_code=status.HTTP_201_CREATED)
@router.post("/bff/v1/citas", status_code=status.HTTP_201_CREATED)
async def crear_cita(
    request: Request,
    body: AgendarIn,
    _: Identidad = Security(identidad_actual, scopes=["citas:escribir"]),
):
    auth = request.headers.get("Authorization", "")
    try:
        return await orchestrator.agendar_cita_completa(
            auth_header=auth,
            franja_id=body.franja_id,
            afiliado_documento=body.afiliado_documento,
            eps_codigo=body.eps_codigo,
            autorizacion_codigo=body.autorizacion_codigo,
        )
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))
    except CircuitOpenError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Fallback activo — servicio vecino temporalmente degradado: {type(exc).__name__}",
        )


@router.get("/v1/citas/{cita_id}")
@router.get("/bff/v1/citas/{cita_id}")
async def consultar_cita(
    request: Request,
    cita_id: str,
    _: Identidad = Security(identidad_actual, scopes=["citas:leer"]),
):
    auth = request.headers.get("Authorization", "")
    try:
        return await orchestrator.obtener_cita(auth, cita_id)
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.delete("/v1/citas/{cita_id}")
@router.delete("/bff/v1/citas/{cita_id}")
async def eliminar_cita(
    request: Request,
    cita_id: str,
    _: Identidad = Security(identidad_actual, scopes=["citas:escribir"]),
):
    auth = request.headers.get("Authorization", "")
    try:
        return await orchestrator.cancelar_cita(auth, cita_id)
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
