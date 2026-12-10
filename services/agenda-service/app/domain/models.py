from dataclasses import dataclass
from datetime import datetime


@dataclass
class FranjaCupoDomain:
    id: str
    sede_id: str
    especialidad: str
    profesional_nombre: str
    fecha_hora_inicio: datetime
    fecha_hora_fin: datetime
    disponible: bool

    def reservar(self) -> None:
        if not self.disponible:
            raise ValueError(f"La franja {self.id} ya no se encuentra disponible.")
        self.disponible = False


def calcular_resumen_ocupacion(franjas: list[FranjaCupoDomain]) -> dict:
    total = len(franjas)
    disponibles = sum(1 for f in franjas if f.disponible)
    ocupados = total - disponibles
    porcentaje = round((ocupados / total) * 100.0, 2) if total > 0 else 0.0

    agrupado: dict[tuple[str, str], dict] = {}
    for f in franjas:
        key = (f.sede_id, f.especialidad)
        if key not in agrupado:
            agrupado[key] = {
                "sede_id": f.sede_id,
                "especialidad": f.especialidad,
                "total": 0,
                "disponibles": 0,
            }
        agrupado[key]["total"] += 1
        if f.disponible:
            agrupado[key]["disponibles"] += 1

    return {
        "total_cupos": total,
        "cupos_ocupados": ocupados,
        "cupos_disponibles": disponibles,
        "porcentaje_ocupacion": porcentaje,
        "detalle_sedes": list(agrupado.values()),
    }
