from unittest.mock import MagicMock, patch

import pytest
from app.domain.security import require_scope, verificar_scopes
from fastapi import HTTPException


def test_verificar_scope_valido():
    verificar_scopes({"scope": "openid agenda:read eps:read"}, "agenda:read")


def test_verificar_scope_insuficiente_lanza_403():
    with pytest.raises(HTTPException) as exc:
        verificar_scopes({"scope": "openid profile"}, "agenda:read")
    assert exc.value.status_code == 403


def test_require_scope_sin_token_lanza_401():
    dep = require_scope("agenda:read")
    with pytest.raises(HTTPException) as exc:
        dep(creds=None)
    assert exc.value.status_code == 401


def test_require_scope_token_valido_con_jwks_mock():
    dep = require_scope("agenda:read")
    creds = MagicMock(credentials="fake.jwt.token")
    fake_key = MagicMock(key="public-key")
    with patch("app.domain.security.get_jwks_client") as mock_jwks, patch(
        "app.domain.security.jwt.decode", return_value={"scope": "agenda:read", "azp": "eps-client"}
    ):
        mock_jwks.return_value.get_signing_key_from_jwt.return_value = fake_key
        payload = dep(creds=creds)
    assert payload["azp"] == "eps-client"

