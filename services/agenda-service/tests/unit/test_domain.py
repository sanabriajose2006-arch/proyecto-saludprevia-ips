from datetime import datetime, timezone

import pytest
from app.domain.models import FranjaCupoDomain, calcular_resumen_ocupacion


def test_reservar_cupo_disponible():
    franja = FranjaCupoDomain(
        id="F1",
        sede_id="bogota-norte",
        especialidad="Medicina General",
        profesional_nombre="Dra. Laura",
        fecha_hora_inicio=datetime.now(timezone.utc),
        fecha_hora_fin=datetime.now(timezone.utc),
        disponible=True,
    )
    franja.reservar()
    assert franja.disponible is False


def test_reservar_cupo_ocupado_lanza_error():
    franja = FranjaCupoDomain(
        id="F2",
        sede_id="bogota-norte",
        especialidad="Medicina General",
        profesional_nombre="Dra. Laura",
        fecha_hora_inicio=datetime.now(timezone.utc),
        fecha_hora_fin=datetime.now(timezone.utc),
        disponible=False,
    )
    with pytest.raises(ValueError):
        franja.reservar()


def test_calcular_resumen_ocupacion():
    now = datetime.now(timezone.utc)
    franjas = [
        FranjaCupoDomain("F1", "sede-1", "Pediatría", "Dr. A", now, now, True),
        FranjaCupoDomain("F2", "sede-1", "Pediatría", "Dr. A", now, now, False),
    ]
    resumen = calcular_resumen_ocupacion(franjas)
    assert resumen["total_cupos"] == 2
    assert resumen["cupos_ocupados"] == 1
    assert resumen["cupos_disponibles"] == 1
    assert resumen["porcentaje_ocupacion"] == 50.0
