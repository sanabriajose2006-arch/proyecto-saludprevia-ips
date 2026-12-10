# Entregable E5 (Semana 6) — Resiliencia y Observabilidad

**Estudiante:** José Luis Pineda Sanabria

## 1. Patrón de resiliencia implementado
- **Circuit Breaker + Retry (backoff exponencial + jitter) + Timeout** en `ips-bff` al invocar `eps-auth-service`.
- Demostración reproducible mediante `scripts/chaos.sh` (deteniendo y levantando `eps-auth-service`).

## 2. Observabilidad (OpenTelemetry + Prometheus + Grafana + Tempo)
- Trazas distribuidas end-to-end (`Traefik` → `ips-bff` → `agenda-service` / `eps-auth-service` / `citas-service`) con *spans* manuales de dominio y `trace_id` en logs JSON.
- Catálogo de SLIs/SLOs documentado en `docs/arquitectura.md` (Sección 10.3).
- Decisión documentada en `docs/adr/ADR-003-resiliencia-y-observabilidad.md`.
