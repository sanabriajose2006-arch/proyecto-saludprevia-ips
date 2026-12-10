# Entregable E6 (Semana 7) — Seguridad de la Arquitectura

**Estudiante:** José Luis Pineda Sanabria

## 1. Modelo OAuth 2.1 / OIDC (Keycloak 26)
- Realm `saludprevia` exportado en `platform/identity/` para arranque automático sin configuración manual.
- Flujos soportados: Authorization Code + PKCE (clientes interactivos) y Client Credentials (integración máquina-a-máquina para EPS).

## 2. Validación JWT y Scopes en `api-publica`
- Validación de firma RS256 contra JWKS de Keycloak, `iss`, `aud` y `exp`.
- Matriz de permisos:
  - `GET /public/v1/ocupacion` → requiere scope `agenda:read`.
  - `GET /public/v1/autorizaciones/{codigo}` → requiere scope `eps:read`.
- Cumplimiento de `RNF-A6`: cero datos clínicos en las respuestas públicas.
- Decisión documentada en `docs/adr/ADR-004-modelo-de-seguridad.md`.
