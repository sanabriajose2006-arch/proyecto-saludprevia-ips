from datetime import date, timedelta

from app.domain.models import AfiliadoDomain, AutorizacionDomain, validar_cobertura


def test_cobertura_medicina_general_afiliado_activo():
    af = AfiliadoDomain("10203040", "EPS-SANITAS", True)
    ok, _ = validar_cobertura(af, None, "Medicina General", date.today())
    assert ok is True


def test_cobertura_afiliado_inactivo_rechazada():
    af = AfiliadoDomain("10203040", "EPS-SANITAS", False)
    ok, _ = validar_cobertura(af, None, "Medicina General", date.today())
    assert ok is False


def test_cobertura_especialidad_con_autorizacion_vigente():
    af = AfiliadoDomain("50607080", "EPS-SURA", True)
    aut = AutorizacionDomain("AUT-1", "50607080", "EPS-SURA", "Pediatría", date.today() + timedelta(days=10), "VIGENTE")
    ok, _ = validar_cobertura(af, aut, "Pediatría", date.today())
    assert ok is True
