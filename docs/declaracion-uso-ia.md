# Declaración de Uso de Asistentes de Inteligencia Artificial

**Asignatura:** Fundamentos de Arquitectura (Código 1419) — Politécnico Internacional I.E.S.  
**Proyecto:** Plataforma de Agendamiento y Gestión de Citas Médicas — SaludPrevia IPS (Opción A)  
**Estudiante:** José Luis Pineda Sanabria  
**Fecha:** 2026-12-09

---

## 1. Principio rector

En cumplimiento de la política de integridad académica del proyecto integrador (Sección 11), se declara de forma transparente el uso de asistentes de inteligencia artificial durante la elaboración de este proyecto, asumiendo total responsabilidad sobre la comprensión, verificación y sustentación de cada artefacto entregado.

---

## 2. Registro de uso por componente

| Área / Artefacto | Herramienta utilizada | Propósito de uso | Verificación y comprensión realizada |
| :--- | :--- | :--- | :--- |
| **Documentación de arquitectura y ADRs** (`docs/arquitectura.md`, `docs/adr/*.md`) | Asistente IA (Gemini / Antigravity) | Estructuración en formato arc42 y plantilla Nygard, redacción técnica y trazabilidad entre RFs, RNFs y decisiones arquitectónicas. | Revisión completa de cada sección frente a los requisitos de la Opción A (`RF-A1`–`RF-A8`, `RNF-A1`–`RNF-A6`) y ajuste manual de supuestos y métricas. |
| **Diagramas como código** (`docs/diagramas/*.puml`, `*.mmd`) | Asistente IA (Gemini / Antigravity) | Generación de fuentes PlantUML / Mermaid para vistas C4 (niveles 1–3) y diagramas UML de componentes, despliegue y secuencia. | Validación de correspondencia exacta con los 5 servicios, puertos, protocolos y flujos reales del `docker-compose.yml`. |
| **Contrato OpenAPI 3.1** (`api/openapi.yaml`) | Asistente IA (Gemini / Antigravity) | Redacción del esquema OpenAPI 3.1 para `api-publica`, esquemas de seguridad OAuth2/OIDC y códigos de error. | Validación de sintaxis y contraste contra los endpoints y *scopes* implementados en FastAPI. |
| **Código de microservicios y pruebas** (`services/*`) | Asistente IA (Gemini / Antigravity) | Andamiaje de microservicios en Python 3.13 + FastAPI 0.151, modelos SQLAlchemy 2.1, migraciones Alembic, instrumentación OpenTelemetry y pruebas con `pytest`. | Ejecución local de pruebas unitarias y de integración, revisión línea a línea de la lógica de dominio, pruebas de caos y trazas en Grafana/Tempo. |
| **Infraestructura y CI** (`docker-compose.yml`, `platform/*`, `.github/workflows/ci.yml`) | Asistente IA (Gemini / Antigravity) | Configuración de contenedores, Traefik v3, realm de Keycloak 26, colector OpenTelemetry, Prometheus, Grafana y pipeline de GitHub Actions. | Prueba de arranque limpio con `docker compose up -d`, verificación de puertos bloqueados, validación de JWT/JWKS (401/403/200) y ejecución de `smoke_test.sh`. |

---

## 3. Declaración del estudiante

Declaro que:
1. Comprendo el diseño arquitectónico, la comunicación síncrona y asíncrona, los patrones de resiliencia, la instrumentación de observabilidad y el modelo de seguridad OAuth 2.1 / OIDC implementados en el proyecto.
2. Estoy en capacidad de explicar y sustentar en vivo cualquier parte del sistema, sus diagramas y su código ante el docente y los pares evaluadores.

**Firma:**  
José Luis Pineda Sanabria  
*Estudiante — Tecnología en Desarrollo de Software y Aplicativos Móviles*
