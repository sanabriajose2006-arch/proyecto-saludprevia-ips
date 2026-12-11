from fastapi import Depends, HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer, SecurityScopes
import jwt
from pydantic import BaseModel, ConfigDict
from app.config import settings

bearer_scheme = HTTPBearer(auto_error=False)


class Identidad(BaseModel):
    model_config = ConfigDict(frozen=True)
    sub: str
    scopes: frozenset[str] = frozenset()


def verificar_jwt_rs256(token: str) -> dict:
    if not settings.jwt_public_key:
        raise jwt.InvalidKeyError("JWT_PUBLIC_KEY no configurada")
    pub_pem = settings.jwt_public_key.replace("\\n", "\n")
    return jwt.decode(
        token,
        pub_pem,
        algorithms=["RS256"],
        audience=settings.jwt_audience,
        issuer=settings.jwt_issuer,
        options={"require": ["exp", "iat", "iss", "aud", "sub"]},
    )


async def identidad_actual(
    security_scopes: SecurityScopes,
    creds: HTTPAuthorizationCredentials | None = Security(bearer_scheme),
) -> Identidad:
    if not creds or not creds.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token Bearer ausente",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        claims = verificar_jwt_rs256(creds.credentials)
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    otorgados = frozenset(str(claims.get("scope", "")).split())
    faltan = set(security_scopes.scopes) - otorgados
    if faltan:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Faltan scopes: {sorted(faltan)}",
        )
    return Identidad(sub=str(claims["sub"]), scopes=otorgados)
