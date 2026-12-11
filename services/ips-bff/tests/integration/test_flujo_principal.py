import time
from unittest.mock import AsyncMock, patch

import jwt
from app.config import settings
from app.main import app
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

client = TestClient(app)

_priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
_priv_pem = _priv.private_bytes(
    serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
).decode()
_pub_pem = _priv.public_key().public_bytes(
    serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
).decode()


def _make_token(sub="paciente-1", scope="agenda:leer citas:leer citas:escribir", aud="saludprevia-api", exp_offset=300):
    now = int(time.time())
    return jwt.encode(
        {"sub": sub, "scope": scope, "aud": aud, "iss": settings.jwt_issuer, "iat": now, "exp": now + exp_offset},
        _priv_pem,
        algorithm="RS256",
    )


def test_health_y_ready():
    r1 = client.get("/health/live")
    assert r1.status_code == 200
    assert r1.json()["status"] == "ok"

    r2 = client.get("/health/ready")
    assert r2.status_code == 200


def test_bff_sin_token_devuelve_401():
    resp = client.get("/v1/cupos")
    assert resp.status_code == 401


def test_bff_token_sin_scope_devuelve_403():
    settings.jwt_public_key = _pub_pem
    tok = _make_token(scope="solo:lectura")
    resp = client.get("/v1/cupos", headers={"Authorization": f"Bearer {tok}"})
    assert resp.status_code == 403


def test_bff_token_audiencia_ajena_devuelve_401():
    settings.jwt_public_key = _pub_pem
    tok = _make_token(aud="otra-api")
    resp = client.get("/v1/cupos", headers={"Authorization": f"Bearer {tok}"})
    assert resp.status_code == 401


def test_flujo_principal_agendamiento_integrado():
    settings.jwt_public_key = _pub_pem
    tok = _make_token()
    mock_result = {
        "cita": {"id": "CIT-DEMO01", "franja_id": "FR-BOG-001", "estado": "RESERVADA"},
        "cupo": {"id": "FR-BOG-001", "disponible": False},
        "circuit_breaker_state": "CLOSED",
    }
    with patch("app.services.orchestrator.agendar_cita_completa", new=AsyncMock(return_value=mock_result)):
        resp = client.post(
            "/v1/citas",
            json={
                "franja_id": "FR-BOG-001",
                "afiliado_documento": "10203040",
                "eps_codigo": "EPS-SANITAS",
            },
            headers={"Authorization": f"Bearer {tok}"},
        )
    assert resp.status_code == 201
    data = resp.json()
    assert data["cita"]["estado"] == "RESERVADA"
    assert data["circuit_breaker_state"] == "CLOSED"


def test_anti_bola_cita_ajena_devuelve_404():
    settings.jwt_public_key = _pub_pem
    tok = _make_token(sub="otro-usuario")
    with patch("app.services.orchestrator.obtener_cita", new=AsyncMock(side_effect=LookupError("Cita no encontrada"))):
        resp = client.get("/v1/citas/CIT-AJENA", headers={"Authorization": f"Bearer {tok}"})
    assert resp.status_code == 404
