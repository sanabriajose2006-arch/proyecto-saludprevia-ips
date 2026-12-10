from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from app.domain.resilience import CircuitOpenError
from app.services import orchestrator

router = APIRouter(prefix="/bff")


class AgendarIn(BaseModel):
    franja_id: str
    afiliado_documento: str
    eps_codigo: str
    autorizacion_codigo: str | None = None


@router.get("/v1/cupos")
async def get_cupos(sede_id: str | None = None, especialidad: str | None = None):
    return await orchestrator.buscar_cupos_disponibles(sede_id=sede_id, especialidad=especialidad)


@router.post("/v1/citas", status_code=status.HTTP_201_CREATED)
async def crear_cita(body: AgendarIn):
    try:
        return await orchestrator.agendar_cita_completa(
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
            detail=f"Error temporal comunicando con servicio EPS: {exc}",
        )
