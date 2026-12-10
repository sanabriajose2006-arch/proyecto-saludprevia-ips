from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_y_ready():
    r1 = client.get("/health")
    assert r1.status_code == 200
    assert r1.json()["status"] == "ok"

    r2 = client.get("/ready")
    assert r2.status_code == 200


def test_flujo_principal_agendamiento_integrado():
    mock_result = {
        "cita": {"id": "CIT-DEMO01", "franja_id": "FR-BOG-001", "estado": "RESERVADA"},
        "cupo": {"id": "FR-BOG-001", "disponible": False},
        "circuit_breaker_state": "CLOSED",
    }
    with patch("app.services.orchestrator.agendar_cita_completa", new=AsyncMock(return_value=mock_result)):
        resp = client.post(
            "/bff/v1/citas",
            json={
                "franja_id": "FR-BOG-001",
                "afiliado_documento": "10203040",
                "eps_codigo": "EPS-SANITAS",
            },
        )
    assert resp.status_code == 201
    data = resp.json()
    assert data["cita"]["estado"] == "RESERVADA"
    assert data["circuit_breaker_state"] == "CLOSED"
