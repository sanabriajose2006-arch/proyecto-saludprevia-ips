# Entregable E7 (Semana 8) — Contenedores, CI/CD y Despliegue

**Estudiante:** José Luis Pineda Sanabria

## 1. Contenerización y Orquestación
- `Dockerfile` multi-etapa por cada uno de los 5 microservicios (Python 3.13 slim).
- `docker-compose.yml` único que levanta los 5 microservicios, PostgreSQL 17, Redis 8, Traefik v3, Keycloak 26, OTel Collector, Tempo, Prometheus y Grafana con `healthcheck` y `depends_on` condicional.

## 2. Integración Continua (CI)
- Pipeline en `.github/workflows/ci.yml` con etapas: `lint` (ruff) → `test` (pytest unitarias + integración) → `build` (construcción de imágenes Docker).
- Decisión documentada en `docs/adr/ADR-005-asincronia-y-despliegue.md`.
