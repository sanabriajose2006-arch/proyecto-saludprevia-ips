# Entregable E3 (Semana 4) — Configuración Externalizada y Descubrimiento

**Estudiante:** José Luis Pineda Sanabria

## 1. Separación configuración / secretos
- **Configuración no sensible:** `SERVICE_NAME`, `LOG_LEVEL`, `OTEL_EXPORTER_OTLP_ENDPOINT`, `AGENDA_SERVICE_URL`, `EPS_SERVICE_URL`, `CITAS_SERVICE_URL`.
- **Secretos:** `POSTGRES_USER`, `POSTGRES_PASSWORD`, `DATABASE_URL`, `KEYCLOAK_CLIENT_SECRET` (inyectados vía `.env`, nunca versionados en Git; plantilla en `.env.example`).

## 2. Mecanismo de descubrimiento y Health Checks
- Descubrimiento por **DNS interno de Docker Compose** (`http://agenda-service:8001`, etc.).
- Cada servicio implementa:
  - `GET /health` (*liveness*): confirma que el proceso FastAPI responde.
  - `GET /ready` (*readiness*): verifica conectividad activa con PostgreSQL / Redis antes de recibir tráfico.

## 3. Referencia ADR
- `docs/adr/ADR-002-configuracion-y-descubrimiento.md`
