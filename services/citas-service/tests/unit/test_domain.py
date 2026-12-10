import pytest
from app.domain.models import CitaDomain


def test_crear_cita_valida():
    cita = CitaDomain.crear("FR-BOG-001", "10203040", "EPS-SANITAS")
    assert cita.id.startswith("CIT-")
    assert cita.estado == "RESERVADA"


def test_crear_cita_campos_faltantes_error():
    with pytest.raises(ValueError):
        CitaDomain.crear("", "10203040", "EPS-SANITAS")


def test_confirmar_recordatorio():
    cita = CitaDomain.crear("FR-BOG-001", "10203040", "EPS-SANITAS")
    cita.confirmar_recordatorio()
    assert cita.estado == "CONFIRMADA"
    with pytest.raises(ValueError):
        cita.confirmar_recordatorio()
