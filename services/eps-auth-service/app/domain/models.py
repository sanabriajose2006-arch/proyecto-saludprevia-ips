from dataclasses import dataclass
from datetime import date


@dataclass
class AfiliadoDomain:
    documento: str
    eps_codigo: str
    activo: bool


@dataclass
class AutorizacionDomain:
    codigo: str
    afiliado_documento: str
    eps_codigo: str
    especialidad: str
    vigente_hasta: date
    estado: str


def validar_cobertura(
    afiliado: AfiliadoDomain | None,
    autorizacion: AutorizacionDomain | None,
    especialidad: str,
    hoy: date,
) -> tuple[bool, str]:
    if not afiliado or not afiliado.activo:
        return False, "Afiliado inactivo o no registrado en la EPS"
    if especialidad.lower() == "medicina general":
        return True, "Cobertura directa vigente"
    if not autorizacion:
        return False, "Se requiere autorización vigente para esta especialidad"
    if autorizacion.estado != "VIGENTE" or autorizacion.vigente_hasta < hoy:
        return False, "Autorización vencida o no vigente"
    if autorizacion.especialidad.lower() != especialidad.lower():
        return False, "La autorización no corresponde a la especialidad solicitada"
    return True, "Autorización válida y vigente"
