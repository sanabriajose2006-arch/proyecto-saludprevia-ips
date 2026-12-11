import jwt
from app.config import settings
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient

bearer_scheme = HTTPBearer(auto_error=False)
_jwks_client: PyJWKClient | None = None


def get_jwks_client() -> PyJWKClient:
    global _jwks_client
    if _jwks_client is None:
        _jwks_client = PyJWKClient(settings.keycloak_jwks_url)
    return _jwks_client


def verificar_scopes(payload: dict, required_scope: str) -> None:
    scopes_str = payload.get("scope", "")
    token_scopes = set(scopes_str.split()) if isinstance(scopes_str, str) else set()
    if required_scope not in token_scopes:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Scope insuficiente: se requiere '{required_scope}'",
        )


def require_scope(required_scope: str):
    def _dependency(creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)) -> dict:
        if not creds or not creds.credentials:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token Bearer ausente",
            )
        try:
            signing_key = get_jwks_client().get_signing_key_from_jwt(creds.credentials)
            payload = jwt.decode(
                creds.credentials,
                signing_key.key,
                algorithms=["RS256"],
                audience=settings.keycloak_audience,
                issuer=settings.keycloak_issuer,
            )
        except jwt.PyJWTError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Token inválido o expirado: {exc}",
            )
        verificar_scopes(payload, required_scope)
        return payload

    return _dependency
