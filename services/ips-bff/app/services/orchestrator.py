from opentelemetry import trace
from app.config import settings
from app.domain.resilience import CircuitBreaker, call_with_retry_and_cb
from app.infra.clients import get_client

tracer = trace.get_tracer("ips-bff")
eps_cb = CircuitBreaker(
    failure_threshold=settings.cb_failure_threshold,
    recovery_timeout=settings.cb_recovery_timeout_seconds,
)


async def buscar_cupos_disponibles(sede_id: str | None = None, especialidad: str | None = None) -> list[dict]:
    with tracer.start_as_current_span("bff.buscar_cupos"):
        params = {}
        if sede_id:
            params["sede_id"] = sede_id
        if especialidad:
            params["especialidad"] = especialidad
        async with get_client() as client:
            resp = await client.get(f"{settings.agenda_service_url}/cupos", params=params)
            resp.raise_for_status()
            return resp.json()


async def agendar_cita_completa(
    franja_id: str, afiliado_documento: str, eps_codigo: str, autorizacion_codigo: str | None = None
) -> dict:
    with tracer.start_as_current_span("bff.agendar_cita") as span:
        span.set_attribute("bff.franja_id", franja_id)
        span.set_attribute("bff.eps_codigo", eps_codigo)
        async with get_client() as client:
            # 1. Verificar cupo en agenda-service
            cupo_resp = await client.get(f"{settings.agenda_service_url}/cupos/{franja_id}")
            if cupo_resp.status_code == 404:
                raise LookupError("Franja horaria no encontrada")
            cupo_resp.raise_for_status()
            cupo = cupo_resp.json()
            if not cupo["disponible"]:
                raise ValueError("La franja horaria ya fue ocupada")

            # 2. Validar EPS con Circuit Breaker + Retry
            async def _validar_eps():
                r = await client.get(
                    f"{settings.eps_service_url}/validaciones",
                    params={
                        "documento": afiliado_documento,
                        "eps_codigo": eps_codigo,
                        "especialidad": cupo["especialidad"],
                        **({"autorizacion_codigo": autorizacion_codigo} if autorizacion_codigo else {}),
                    },
                )
                r.raise_for_status()
                return r.json()

            eps_val = await call_with_retry_and_cb(eps_cb, _validar_eps)
            if not eps_val["autorizado"]:
                raise PermissionError(eps_val["motivo"])

            # 3. Persistir cita en citas-service y marcar cupo ocupado en agenda-service
            cita_resp = await client.post(
                f"{settings.citas_service_url}/citas",
                json={
                    "franja_id": franja_id,
                    "afiliado_documento": afiliado_documento,
                    "eps_codigo": eps_codigo,
                    "autorizacion_codigo": autorizacion_codigo,
                },
            )
            if cita_resp.status_code == 409:
                raise ValueError("La franja horaria ya tiene una cita reservada")
            cita_resp.raise_for_status()

            res_resp = await client.patch(f"{settings.agenda_service_url}/cupos/{franja_id}/reservar")
            res_resp.raise_for_status()

            return {
                "cita": cita_resp.json(),
                "cupo": res_resp.json(),
                "circuit_breaker_state": eps_cb.state,
            }
