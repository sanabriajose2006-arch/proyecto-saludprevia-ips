# Proyecto Integrador — SaludPrevia IPS (Arquitectura Objetivo en la Nube)

Sistema distribuido basado en microservicios para el **agendamiento y gestión de citas médicas** de **SaludPrevia IPS** (Opción A del catálogo de dominios), desarrollado para la asignatura **Fundamentos de Arquitectura (Código 1419)** — Politécnico Internacional I.E.S.

- **Autor (Modalidad individual):** José Luis Pineda Sanabria
- **Docente:** Edgar Humberto Angel Millán
- **Versión:** `v1.0.0`

---

## 1. Descripción del dominio y alcance

**SaludPrevia IPS** cuenta con cinco sedes en Bogotá y una en Soacha, atendiendo a 180.000 afiliados de cuatro EPS. La plataforma reemplaza agendas locales aisladas por una arquitectura objetivo en la nube con:

1. **Flujo principal implementado de extremo a extremo:** búsqueda de cupos disponibles → validación de afiliado y autorización en EPS (con *Circuit Breaker* y *Retry*) → reserva de cita con auditoría inmutable → publicación y consumo asíncrono de evento `cita.creada` en **Redis 8 Streams**.
2. **API pública para EPS:** consulta de ocupación agregada de agenda y estado de autorizaciones, sin exposición de datos clínicos (Ley 1581 de 2012), protegida con **OAuth 2.1 / OIDC (Keycloak 26)** y *scopes* diferenciados.
3. **Observabilidad y resiliencia:** trazas distribuidas con **OpenTelemetry** (Tempo), métricas RED en **Prometheus / Grafana**, logs estructurados correlacionados con `trace_id` y prueba de caos reproducible.

> **Nota sobre reutilización académica:** Los conceptos generales de dominio sobre agendamiento médico y prevención de solapamiento de horarios se inspiraron parcialmente en el plan académico previo *MediCitas Web* (autoría propia: José Luis Pineda Sanabria). Toda la arquitectura de microservicios, el código, los contratos, los ADRs y los diagramas fueron diseñados específicamente para los requisitos de *Fundamentos de Arquitectura (1419)*.

---

## 2. Arquitectura de microservicios (5 servicios)

| Servicio | Tipo (RT-01) | Responsabilidad principal | Esquema PostgreSQL |
| :--- | :--- | :--- | :--- |
| `agenda-service` | **Core** | Sedes, especialidades, profesionales y franjas/cupos disponibles. | `agenda` |
| `eps-auth-service` | **Core** | Afiliados y vigencia de autorizaciones de las EPS. | `eps` |
| `citas-service` | **Core** | Reservas de citas, estados, auditoría inmutable y productor/consumidor en Redis Streams. | `citas` |
| `ips-bff` | **Compuesto / BFF** | Orquesta el flujo principal para web/móvil y aplica *Circuit Breaker* + *Retry* hacia `eps-auth-service`. | N/A (stateless) |
| `api-publica` | **API Externa** | Expone endpoints públicos para EPS con validación JWT/JWKS y control por *scopes*. | N/A (stateless) |

---

## 3. Requisitos previos

- **Docker** y **Docker Compose v2** (`docker compose version`)
- **Git**
- (Opcional) `make`, `curl`, `jq` para ejecutar los scripts de verificación.

---

## 4. Arranque rápido (un solo comando)

```bash
git clone <URL-DEL-REPOSITORIO>
cd proyecto-saludprevia-ips
cp .env.example .env
docker compose up -d
```

O usando `Makefile`:

```bash
make up
```

### Verificación del sistema

```bash
# Verificar estado de contenedores y health checks
docker compose ps

# Ejecutar flujo principal de extremo a extremo
./scripts/smoke_test.sh

# Ejecutar prueba de caos (Circuit Breaker abriendo y cerrando)
./scripts/chaos.sh
```

---

## 5. Puertos y URLs de acceso (solo Edge y Observabilidad)

> **Seguridad (`RT-04`):** Ningún microservicio interno (`agenda-service`, `eps-auth-service`, `citas-service`, `ips-bff`, `api-publica`) expone puertos hacia el host. Todo el tráfico entra únicamente por **Traefik v3**.

| Componente | URL local | Propósito |
| :--- | :--- | :--- |
| **Edge Server (Traefik v3)** | `http://localhost:80` | Punto único de entrada hacia `/bff/*` y `/public/v1/*` |
| **Dashboard Traefik** | `http://localhost:8080` | Inspección de rutas y estado de backends |
| **Keycloak 26 (OIDC)** | `http://localhost:8081` | Emisor de tokens JWT y endpoint JWKS |
| **Grafana** | `http://localhost:3000` | Tableros RED (Prometheus) y trazas distribuidas (Tempo) |
| **Prometheus** | `http://localhost:9090` | Métricas de servicios |

---

## 6. Pruebas de seguridad y flujo en vivo

1. **Sin token (`401 Unauthorized`):**
   ```bash
   curl -i http://localhost/public/v1/ocupacion
   ```
2. **Token válido sin scope suficiente (`403 Forbidden`):**
   ```bash
   curl -i -H "Authorization: Bearer <TOKEN_SIN_SCOPE>" http://localhost/public/v1/ocupacion
   ```
3. **Token válido con scope `eps:read` (`200 OK`):**
   ```bash
   curl -i -H "Authorization: Bearer <TOKEN_CON_SCOPE>" http://localhost/public/v1/ocupacion
   ```

---

## 7. Estructura del repositorio

```text
proyecto-saludprevia-ips/
├── README.md
├── Makefile
├── docker-compose.yml
├── .env.example
├── .github/workflows/ci.yml
├── api/openapi.yaml
├── services/
│   ├── agenda-service/
│   ├── eps-auth-service/
│   ├── citas-service/
│   ├── ips-bff/
│   └── api-publica/
├── platform/
│   ├── edge/
│   ├── identity/
│   ├── observability/
│   └── db/init/
├── docs/
│   ├── arquitectura.md
│   ├── bitacora.md
│   ├── declaracion-uso-ia.md
│   ├── adr/
│   ├── diagramas/
│   ├── entregables/
│   └── evidencias/
└── scripts/
```
