# ADR-004: Modelo de seguridad OAuth 2.1 / OIDC con Keycloak 26 y Edge único con Traefik v3

## Estado
Aceptada

## Fecha
2026-11-23

## Contexto
La plataforma expone una API pública para que cuatro EPS consulten ocupación agregada y autorizaciones sin acceder a datos clínicos (`RNF-A6`), y requiere controlar el acceso con OAuth 2.1 / OIDC, validación de firma JWT contra JWKS y *scopes* diferenciados (`RT-07`, `CM-05`). Además, los servicios internos no deben ser accesibles directamente desde el exterior, existiendo un único punto de entrada (`RT-04`).

## Decisión
Usaremos **Traefik v3** como *Edge Server / API Gateway* único expuesto al exterior y **Keycloak 26** como proveedor OIDC/OAuth 2.1 (con realm exportado en `platform/identity/`), validando localmente los JWT en `api-publica` contra el endpoint JWKS de Keycloak (firma RS256, `iss`, `aud`, `exp` y *scopes* `agenda:read` / `eps:read`).

## Alternativas consideradas
- **NGINX como proxy inverso manual sin descubrimiento por etiquetas:**
  - *Ventajas:* muy liviano y ampliamente conocido.
  - *Desventajas:* requiere editar archivos de configuración estáticos ante cada cambio de servicio y no integra enrutamiento dinámico por etiquetas Docker ni dashboard nativo.
  - *Motivo de descarte:* Traefik v3 simplifica el enrutamiento dinámico y fue el edge de referencia en las sesiones del curso.
- **Validación de tokens por introspección síncrona en cada petición a Keycloak:**
  - *Ventajas:* revocación inmediata de tokens.
  - *Desventajas:* añade una llamada de red extra por cada petición pública, afectando la latencia p95 (`RNF-A1`) y acoplando disponibilidad al endpoint de introspección.
  - *Motivo de descarte:* la validación criptográfica local con caché de llaves JWKS es más rápida y resiliente.

## Consecuencias
- **Más fácil:** bloquear acceso directo a los 5 microservicios (`RT-04`), probar en vivo respuestas `401` (sin token) y `403` (sin scope), y auditar qué cliente EPS realizó cada consulta.
- **Más difícil:** gestionar la expiración de tokens de corta duración si un token es revocado antes de su `exp`.
- **Pendiente / Negativos aceptados:** se asume una ventana breve de validez hasta la expiración del JWT (`exp`), mitigada usando tiempos de vida cortos en el access token.
