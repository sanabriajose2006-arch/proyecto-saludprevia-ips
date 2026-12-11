from opentelemetry import trace
from app.config import settings
from app.domain.resilience import CircuitBreaker, call_with_retry_and_cb
from app.infra.clients import get_client

tracer = trace.get_tracer("ips-bff")
eps_cb = CircuitBreaker(
    failure_threshold=settings.cb_failure_threshold,
    recovery_timeout=settings.cb_recovery_timeout_seconds,
)
citas_cb = CircuitBreaker(
    failure_threshold=settings.cb_failure_threshold,
    recovery_timeout=settings.cb_recovery_timeout_seconds,
)


async def buscar_cupos_disponibles(
    auth_header: str, sede_id: str | None = None, especialidad: str | None = None
) -> list[dict]:
    with tracer.start_as_current_span("bff.buscar_cupos"):
        params = {}
        if sede_id:
            params["sede_id"] = sede_id
        if especialidad:
            params["especialidad"] = especialidad
        headers = {"Authorization": auth_header}
        async with get_client() as client:
            resp = await client.get(f"{settings.agenda_service_url}/cupos", params=params, headers=headers)
            resp.raise_for_status()
            return resp.json()


async def agendar_cita_completa(
    auth_header: str,
    franja_id: str,
    afiliado_documento: str,
    eps_codigo: str,
    autorizacion_codigo: str | None = None,
) -> dict:
    with tracer.start_as_current_span("bff.agendar_cita") as span:
        span.set_attribute("bff.franja_id", franja_id)
        span.set_attribute("bff.eps_codigo", eps_codigo)
        headers = {"Authorization": auth_header}
        async with get_client() as client:
            # 1. Verificar cupo en agenda-service
            cupo_resp = await client.get(f"{settings.agenda_service_url}/cupos/{franja_id}", headers=headers)
            if cupo_resp.status_code == 404:
                raise LookupError("Franja horaria no encontrada")
            cupo_resp.raise_for_status()
            cupo = cupo_resp.json()
            if not cupo["disponible"]:
                raise ValueError("La franja horaria ya fue ocupada")

            # 2. Validar EPS (si eps_service_url está configurado; con Circuit Breaker + Retry)
            if settings.eps_service_url:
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

            # 3. Persistir cita en citas-service (protegido por Circuit Breaker + Retry)
            async def _crear_cita():
                r = await client.post(
                    f"{settings.citas_service_url}/citas",
                    json={
                        "franja_id": franja_id,
                        "afiliado_documento": afiliado_documento,
                        "eps_codigo": eps_codigo,
                        "autorizacion_codigo": autorizacion_codigo,
                    },
                    headers=headers,
                )
                if r.status_code in (401, 403, 409):
                    return r
                r.raise_for_status()
                return r

            cita_resp = await call_with_retry_and_cb(citas_cb, _crear_cita)
            if cita_resp.status_code == 409:
                raise ValueError("La franja horaria ya tiene una cita reservada")
            cita_resp.raise_for_status()

            res_resp = await client.patch(
                f"{settings.agenda_service_url}/cupos/{franja_id}/reservar", headers=headers
            )
            res_resp.raise_for_status()

            return {
                "cita": cita_resp.json(),
                "cupo": res_resp.json(),
                "circuit_breaker_state": citas_cb.state,
            }


async def obtener_cita(auth_header: str, cita_id: str) -> dict:
    headers = {"Authorization": auth_header}
    async with get_client() as client:
        resp = await client.get(f"{settings.citas_service_url}/citas/{cita_id}", headers=headers)
        if resp.status_code == 404:
            raise LookupError("Cita no encontrada")
        resp.raise_for_status()
        return resp.json()


async def cancelar_cita(auth_header: str, cita_id: str) -> dict:
    headers = {"Authorization": auth_header}
    async with get_client() as client:
        resp = await client.delete(f"{settings.citas_service_url}/citas/{cita_id}", headers=headers)
        if resp.status_code == 404:
            raise LookupError("Cita no encontrada")
        if resp.status_code == 409:
            raise ValueError("La cita ya se encuentra cancelada")
        resp.raise_for_status()
        return resp.json()
