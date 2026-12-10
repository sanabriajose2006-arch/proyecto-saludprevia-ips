# Bitácora del Proyecto — SaludPrevia IPS

**Autor (Individual):** José Luis Pineda Sanabria  
**Asignatura:** Fundamentos de Arquitectura (Código 1419) — Politécnico Internacional I.E.S.

---

| Semana | Fecha | Hito / Actividad realizada | Artefacto / Entregable | Estado |
| :--- | :--- | :--- | :--- | :--- |
| **S1** | 2026-10-12 | Selección de dominio (Opción A: SaludPrevia IPS), definición de visión, actores, supuestos y diagnóstico inicial de atributos de calidad. | `docs/entregables/E0/` | Completado |
| **S2** | 2026-10-19 | Delimitación de *Bounded Contexts*, clasificación en 5 microservicios (3 core, 1 BFF, 1 API pública), diagramas C4 niveles 1 y 2, y `ADR-001`. | `docs/entregables/E1/`, `docs/adr/ADR-001-descomposicion-en-servicios.md` | Completado |
| **S3** | 2026-10-26 | Modelado del flujo principal en secuencia UML, matriz de comunicación síncrona/asíncrona, cálculo de disponibilidad compuesta y estrategia de escalado X/Y/Z. | `docs/entregables/E2/` | Completado |
| **S4** | 2026-11-02 | Configuración externalizada (`pydantic-settings`, `.env.example`), descubrimiento por DNS interno, endpoints `/health` y `/ready`, y `ADR-002`. | `docs/entregables/E3/`, `docs/adr/ADR-002-configuracion-y-descubrimiento.md` | Completado |
| **S5** | 2026-11-09 | Diseño del Edge Server (Traefik v3), bloqueo de puertos internos, contrato OpenAPI 3.1 de `api-publica` y consolidación del `ips-bff`. | `docs/entregables/E4/`, `api/openapi.yaml` | Completado |
| **S6** | 2026-11-16 | Implementación de *Circuit Breaker* + *Retry*, instrumentación OpenTelemetry (trazas + métricas RED + logs con `trace_id`), catálogo de SLOs y `ADR-003`. | `docs/entregables/E5/`, `docs/adr/ADR-003-resiliencia-y-observabilidad.md` | Completado |
| **S7** | 2026-11-23 | Integración de Keycloak 26 (OAuth 2.1 / OIDC, PKCE, JWKS), validación de scopes en `api-publica`, y `ADR-004`. | `docs/entregables/E6/`, `docs/adr/ADR-004-modelo-de-seguridad.md` | Completado |
| **S8** | 2026-11-30 | Orquestación completa en `docker-compose.yml` (arranque en 1 comando), pipeline CI en GitHub Actions, pruebas unitarias/integración y `ADR-005`. | `docs/entregables/E7/`, `docs/adr/ADR-005-asincronia-y-despliegue.md` | Completado |
| **S9** | 2026-12-09 | Consolidación final de `docs/arquitectura.md`, evidencias, declaración de uso de IA y preparación para tag `v1.0.0` y sustentación. | `docs/arquitectura.md`, `docs/declaracion-uso-ia.md` | En progreso |
