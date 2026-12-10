# Documento de Arquitectura de Software — SaludPrevia IPS

**Proyecto Integrador:** Arquitectura Objetivo en la Nube  
**Dominio:** Opción A — Plataforma de agendamiento y gestión de citas médicas para una IPS (*SaludPrevia IPS*)  
**Asignatura:** Fundamentos de Arquitectura (Código 1419) — Politécnico Internacional I.E.S.  
**Autor:** José Luis Pineda Sanabria  
**Docente:** Edgar Humberto Angel Millán  
**Versión:** 1.0.0 — **Fecha:** 2026-12-09

---

## 1. Introducción y objetivos

### 1.1 Resumen de los requerimientos del cliente

**SaludPrevia IPS** es una institución prestadora de servicios de salud de mediana complejidad con cinco sedes en Bogotá y una en Soacha, que atiende a 180.000 usuarios afiliados a cuatro EPS. Actualmente gestiona sus agendas en sistemas de escritorio aislados por sede con consolidación nocturna manual, lo que genera sobrecupos, citas duplicadas y una tasa de inasistencia del 23 %.

La plataforma objetivo en la nube debe centralizar la oferta de cupos, validar la afiliación y autorización en la EPS antes de confirmar citas, notificar y confirmar por canales asíncronos, liberar cupos no confirmados y exponer una API pública segura para que las EPS consulten ocupación agregada y estado de autorizaciones sin acceder a datos clínicos.

#### Requerimientos funcionales del dominio (RF-A1 a RF-A8)

| ID | Descripción | Estado en la entrega `v1.0.0` |
| :--- | :--- | :--- |
| **RF-A1** | Registrar y consultar la agenda de disponibilidad de cada profesional por sede, especialidad y franja horaria. | Implementado (`agenda-service`) |
| **RF-A2** | Buscar cupos disponibles filtrando por especialidad, sede, profesional y rango de fechas, y reservar una cita. | Implementado (`ips-bff` + `agenda-service` + `citas-service`) |
| **RF-A3** | Validar, antes de confirmar la cita, que el usuario esté activo en la EPS y cuente con autorización vigente cuando aplique. | Implementado (`ips-bff` + `eps-auth-service`) |
| **RF-A4** | Enviar recordatorios automáticos y registrar la confirmación del usuario. | Implementado flujo asíncrono de evento `cita.creada` (Redis 8 Streams) |
| **RF-A5** | Liberar automáticamente el cupo de citas no confirmadas 12 h antes y ofrecerlo a lista de espera. | Modelado en arquitectura; evento `cita.liberada` preparado en `citas-service` |
| **RF-A6** | Registrar el desenlace de la cita (atendida, inasistencia, cancelada) y su causa. | Modelado en esquema de `citas-service` |
| **RF-A7** | Exponer a las EPS una API pública para consultar ocupación agregada de agenda y estado de autorizaciones sin datos clínicos. | Implementado (`api-publica` + Keycloak 26) |
| **RF-A8** | Generar tablero operativo de indicadores (oportunidad, inasistencia, ocupación). | Modelado; métricas operativas y RED expuestas en Grafana |

### 1.2 Objetivos de calidad priorizados

| Prioridad | Atributo de calidad | Meta cuantificada (RNF origen) | Mecanismo arquitectónico principal |
| :--- | :--- | :--- | :--- |
| **1** | **Seguridad y privacidad** | Cero exposición de datos clínicos en API pública; validación JWT/JWKS y *scopes* por endpoint; auditoría inmutable por 5 años (`RNF-A4`, `RNF-A6`, `RT-07`). | Keycloak 26 (OAuth 2.1 / OIDC), Traefik como único punto de entrada, tabla de auditoría append-only en `citas-service`. |
| **2** | **Desempeño (Latencia)** | Búsqueda de cupos $\le 400\text{ ms}$ en p95 y $\le 900\text{ ms}$ en p99 medidos en el edge (`RNF-A1`). | Consultas indexadas en `agenda-service`, comunicación interna HTTP/1.1 keep-alive, BFF sin estado. |
| **3** | **Disponibilidad y resiliencia** | $99{,}5\ \%$ mensual en agendamiento ($\le 3\text{ h } 39\text{ min}$ caída/mes); supervivencia a caída de un servicio vecino (`RNF-A2`, `RT-05`). | *Circuit Breaker* + *Retry* con backoff exponencial y jitter en `ips-bff`, health checks `/health` y `/ready`, desacoplamiento asíncrono con Redis Streams. |
| **4** | **Escalabilidad** | Soportar 600 usuarios concurrentes en hora pico (lunes 06:00–09:00) y 45 reservas/min sin degradar p95 (`RNF-A3`). | Servicios stateless escalables horizontalmente (Eje X), partición funcional por dominio (Eje Y), índices por sede/fecha. |
| **5** | **Observabilidad** | 100 % de peticiones del flujo principal con `trace_id` correlacionado en edge, BFF, servicios core y logs (`RT-06`). | OpenTelemetry SDK 1.45 + OTel Collector + Tempo + Prometheus + Grafana. |

### 1.3 Partes interesadas (*Stakeholders*) y sus expectativas

| Parte interesada | Rol / Interés | Expectativas clave |
| :--- | :--- | :--- |
| **Pacientes / Afiliados** | Usuarios finales (web y móvil). | Consultar cupos reales sin sobrecupos, reservar rápido y recibir confirmación. |
| **SaludPrevia IPS (Dirección y Sedes)** | Propietario del sistema. | Unificar las 6 sedes, reducir inasistencia (23 %) y eliminar consolidaciones manuales. |
| **EPS contratantes (4 EPS)** | Consumidores externos de la API. | Consultar ocupación agregada y estado de autorizaciones de forma segura y auditable. |
| **Profesionales de salud y recepción** | Operación diaria. | Agenda actualizada en tiempo real y control estricto de disponibilidad. |
| **Equipo de desarrollo y operación** | Construcción y mantenimiento. | Sistema reproducible con un comando (`docker compose up -d`), trazable y fácil de depurar. |
| **Docente / Evaluador** | Auditor académico. | Cumplimiento verificable de `RT-01`–`RT-12` y `CM-01`–`CM-10`. |

---

## 2. Restricciones de la arquitectura

### 2.1 Restricciones técnicas

| Categoría | Restricción obligatoria | Referencia |
| :--- | :--- | :--- |
| **Lenguaje y framework** | Python 3.13 y FastAPI 0.151 en todos los servicios HTTP; Pydantic 2.14 y `pydantic-settings`. | Sección 5.1 |
| **Persistencia** | SQLAlchemy 2.1 sobre PostgreSQL 17 con migraciones Alembic; un esquema por servicio sin tablas compartidas. | Sección 5.1, `RT-08` |
| **Mensajería** | Redis 8 Streams para comunicación asíncrona con manejo de idempotencia. | Sección 5.1, `RT-09` |
| **Edge / API Gateway** | Traefik v3 como punto único de entrada; servicios internos sin puertos publicados al host. | Sección 5.1, `RT-04` |
| **Identidad** | Keycloak 26 (OAuth 2.1 / OIDC, Authorization Code + PKCE, JWT + JWKS). | Sección 5.1, `RT-07` |
| **Observabilidad** | OpenTelemetry SDK 1.45 (instrumentación propia) + Prometheus + Grafana + Tempo. | Sección 5.1, `RT-06` |
| **Contenedores y CI** | Docker y Docker Compose v2 (arranque con 1 comando) + GitHub Actions CI. | `RT-10`, `RT-11` |

### 2.2 Restricciones organizacionales y normativas

- **Modalidad individual:** El diseño, código, documentación y sustentación son ejecutados por un único integrante (José Luis Pineda Sanabria), priorizando claridad modular y mantenibilidad.
- **Ley 1581 de 2012 (Colombia) y normativa de historia clínica electrónica:** Los datos clínicos sensibles no pueden exponerse en la API pública para EPS; todo acceso o mutación relevante requiere trazabilidad de usuario, fecha, hora y recurso (`RNF-A4`, `RNF-A6`).
- **Política de integridad académica:** Reutilización conceptual declarada en `README.md` y uso de IA declarado en `docs/declaracion-uso-ia.md`.

---

## 3. Contexto y alcance del sistema

### 3.1 Contexto de negocio (C4 Nivel 1)

El sistema **SaludPrevia IPS Cloud** interactúa con tres actores principales y un sistema externo de identidad:
- **Paciente / Recepcionista:** Consulta disponibilidad y agenda citas médicas a través de canales web o móvil (consumiendo `ips-bff` vía Traefik).
- **EPS Externa:** Consulta la ocupación agregada por sede/especialidad y el estado de autorizaciones mediante `api-publica` vía Traefik, autenticándose contra **Keycloak 26**.
- **Servicio de Notificaciones (Simulado/Consumidor):** Procesa eventos `cita.creada` desde Redis Streams para enviar recordatorios.

*(Ver diagrama fuente en `docs/diagramas/c4-01-contexto.puml` / `.mmd`)*

### 3.2 Contexto técnico e interfaces externas

| Interfaz externa | Protocolo / Formato | Autenticación | Propósito |
| :--- | :--- | :--- | :--- |
| **Edge Web/Móvil** (`/bff/*`) | HTTPS/HTTP REST (JSON) | Sesión / OIDC (Keycloak) | Búsqueda de cupos y reserva de citas para clientes internos/pacientes. |
| **API Pública EPS** (`/public/v1/*`) | HTTPS/HTTP REST (JSON, OpenAPI 3.1) | OAuth 2.1 Bearer JWT (`eps:read`, `agenda:read`) | Consulta de ocupación agregada y estado de autorizaciones (`RF-A7`). |
| **OIDC Provider** (`keycloak:8080`) | OAuth 2.1 / OIDC / JWKS | Client Credentials / Auth Code + PKCE | Emisión de tokens y publicación de llaves públicas JWKS. |

---

## 4. Estrategia de solución

### 4.1 Decisiones tecnológicas fundamentales

1. **Arquitectura de microservicios desacoplada por *Bounded Contexts*** con base de datos lógica aislada por servicio (esquemas independientes en PostgreSQL 17) para evitar acoplamiento por tablas compartidas.
2. **Patrón Edge + BFF + API Pública:** Traefik v3 centraliza el enrutamiento y oculta la red interna; `ips-bff` absorbe la orquestación del flujo de reserva para no acoplar el cliente a 3 servicios *core*; `api-publica` aísla el contrato público de las EPS aplicando proyección estricta de datos sin información clínica.
3. **Resiliencia en llamadas críticas:** `ips-bff` protege la llamada a `eps-auth-service` con *Circuit Breaker* (umbral de fallos y recuperación automática), *Retry* con backoff exponencial + jitter y *Timeout* acotado.
4. **Asincronía basada en eventos:** `citas-service` desacopla el envío de recordatorios mediante **Redis 8 Streams** (`XADD` / `XREADGROUP`) con registro de `event_id` procesados para garantizar idempotencia.

### 4.2 Descomposición del dominio y *Bounded Contexts*

| Bounded Context | Responsabilidad de negocio | Entidades principales | Servicio asignado |
| :--- | :--- | :--- | :--- |
| **Agenda y Capacidad** | Oferta de citas por sede, especialidad, médico y franja horaria. | `Sede`, `Profesional`, `FranjaCupo` | `agenda-service` |
| **Afiliación y Autorizaciones EPS** | Vigencia del afiliado en su EPS y validez de órdenes/autorizaciones. | `Afiliado`, `AutorizacionEPS` | `eps-auth-service` |
| **Gestión de Citas y Auditoría** | Ciclo de vida de la cita, prevención de sobrecupo y bitácora inmutable. | `Cita`, `EventoAuditoria`, `EventoProcesado` | `citas-service` |
| **Experiencia de Agendamiento** | Orquestación de búsqueda y reserva para canal web/móvil. | Agregaciones DTO (sin persistencia) | `ips-bff` |
| **Exposición B2B para EPS** | Agregación de ocupación y consulta segura de autorizaciones. | Proyecciones públicas DTO | `api-publica` |

### 4.3 Clasificación de servicios (`RT-01`, `CM-02`)

| Servicio | Clasificación | Puerto interno | Depende de |
| :--- | :--- | :--- | :--- |
| `agenda-service` | **Core** | `8001` | PostgreSQL (esquema `agenda`) |
| `eps-auth-service` | **Core** | `8002` | PostgreSQL (esquema `eps`) |
| `citas-service` | **Core** | `8003` | PostgreSQL (esquema `citas`), Redis 8 Streams |
| `ips-bff` | **Compuesto / BFF** | `8000` | `agenda-service`, `eps-auth-service`, `citas-service` |
| `api-publica` | **API de exposición externa** | `8004` | `agenda-service`, `eps-auth-service`, Keycloak (JWKS) |

---

## 5. Vista de bloques de construcción

### 5.1 Nivel 1: Contenedores (C4 Nivel 2)

El sistema se compone de:
- **Edge:** Traefik v3 (único contenedor con puerto `80` y `8080` expuestos).
- **5 Microservicios FastAPI 0.151 (Python 3.13):** `ips-bff`, `api-publica`, `agenda-service`, `eps-auth-service`, `citas-service`.
- **Datos y Mensajería:** PostgreSQL 17 (esquemas `agenda`, `eps`, `citas`, `keycloak`) y Redis 8 (Streams).
- **Identidad:** Keycloak 26.
- **Observabilidad:** OpenTelemetry Collector, Tempo, Prometheus y Grafana.

*(Ver `docs/diagramas/c4-02-contenedores.puml` / `.mmd`)*

### 5.2 Nivel 2: Componentes de los servicios clave (C4 Nivel 3)

Cada microservicio sigue una arquitectura en capas limpia:
- `app/api/`: Routers FastAPI, validación Pydantic 2.14, endpoints `/health` y `/ready`, verificación JWT en `api-publica`.
- `app/services/`: Casos de uso, orquestación, *Circuit Breaker* (en `ips-bff`) y productor/consumidor de eventos (en `citas-service`).
- `app/domain/`: Entidades puras, reglas de negocio (ej. no permitir reserva en cupo ocupado o sin autorización) sin dependencia de FastAPI ni SQLAlchemy (objetivo $\ge 60\ \%$ de cobertura unitaria).
- `app/infra/`: Repositorios SQLAlchemy 2.1 async, clientes HTTP `httpx` con propagación de contexto OpenTelemetry (`traceparent`), cliente Redis Streams.

*(Ver `docs/diagramas/c4-03-componentes-citas.puml` y `docs/diagramas/c4-03-componentes-bff.puml`)*

### 5.3 Modelo de datos por servicio

- **Esquema `agenda` (`agenda-service`):**
  - `sedes(id, nombre, ciudad, direccion)`
  - `profesionales(id, nombre, especialidad, sede_id)`
  - `franjas_cupo(id, profesional_id, sede_id, fecha_hora_inicio, fecha_hora_fin, disponible)` — índice compuesto `(sede_id, fecha_hora_inicio, disponible)` para cumplir `RNF-A1`.
- **Esquema `eps` (`eps-auth-service`):**
  - `afiliados(id, documento, nombre_completo, eps_codigo, activo)`
  - `autorizaciones(id, codigo_autorizacion, afiliado_documento, especialidad, vigente_hasta, estado)`
- **Esquema `citas` (`citas-service`):**
  - `citas(id, franja_id, afiliado_documento, eps_codigo, autorizacion_codigo, estado, creada_en)` — restricción `UNIQUE(franja_id)` para citas activas (evita doble reserva).
  - `auditoria_eventos(id, entidad, entidad_id, accion, actor, trace_id, detalle_json, creado_en)` — tabla inmutable (`RNF-A4`).
  - `eventos_procesados(event_id, consumidor, procesado_en)` — garantía de idempotencia (`RT-09`).

---

## 6. Vista de tiempo de ejecución

### 6.1 Escenario 1: Flujo principal de negocio (síncrono)

1. Cliente envía `POST /bff/v1/citas` a **Traefik**.
2. Traefik enruta a **`ips-bff`**, iniciando/propagando el `trace_id` de OpenTelemetry.
3. `ips-bff` consulta `GET /cupos/{franja_id}` en **`agenda-service`** para confirmar disponibilidad.
4. `ips-bff` consulta `GET /validaciones` en **`eps-auth-service`** (protegido por *Circuit Breaker* + *Retry*) para verificar afiliación activa y autorización.
5. `ips-bff` invoca `POST /citas` en **`citas-service`**, que registra la cita, inserta en `auditoria_eventos` (con `trace_id`), marca el cupo ocupado en `agenda-service` (o publica reserva) y responde `201 Created`.

*(Ver `docs/diagramas/uml-secuencia-flujo-principal.puml`)*

### 6.2 Escenario 2: Flujo asíncrono por eventos

1. Al confirmar la cita, **`citas-service`** publica el evento `cita.creada` (`event_id`, `cita_id`, `documento`, `trace_id`) en el stream `stream:citas` de **Redis 8**.
2. El consumidor en segundo plano (`recordatorios-worker` dentro de `citas-service`) lee el mensaje mediante *Consumer Group* (`XREADGROUP`).
3. Verifica en `eventos_procesados` si `event_id` ya fue atendido (idempotencia).
4. Registra el envío del recordatorio en `auditoria_eventos`, confirma el mensaje (`XACK`) y guarda el `event_id`.

*(Ver `docs/diagramas/uml-secuencia-flujo-asincrono.puml`)*

### 6.3 Escenario 3: Comportamiento ante falla (resiliencia)

1. Se degrada o detiene **`eps-auth-service`** (`scripts/chaos.sh`).
2. `ips-bff` intenta validar la EPS; tras agotar los reintentos con backoff exponencial, el **Circuit Breaker** supera el umbral de fallos y cambia de estado `CLOSED` → **`OPEN`**.
3. Las siguientes peticiones fallan rápido (*fail-fast* en $< 20\text{ ms}$) devolviendo `503 Service Unavailable` con mensaje controlado (`fallback`) sin saturar hilos ni esperar timeouts largos, quedando registrado en logs y en la traza de Tempo.
4. Al restablecer `eps-auth-service`, tras la ventana de recuperación (`HALF-OPEN`), una petición exitosa cierra nuevamente el circuito (`CLOSED`).

*(Ver `docs/diagramas/uml-secuencia-escenario-falla.puml`)*

---

## 7. Vista de despliegue

### 7.1 Diagrama de despliegue UML

Todos los nodos se ejecutan como contenedores Docker en dos redes aisladas:
- **`edge_net`:** Traefik v3, `ips-bff`, `api-publica`, Keycloak 26, Grafana.
- **`internal_net`:** `ips-bff`, `api-publica`, `agenda-service`, `eps-auth-service`, `citas-service`, PostgreSQL 17, Redis 8, OTel Collector, Tempo, Prometheus.

*(Ver `docs/diagramas/uml-despliegue.puml`)*

### 7.2 Topología de contenedores y redes

- **Único punto de entrada:** Solo Traefik (`80`, `8080`), Keycloak (`8081` para obtención de tokens en pruebas), Grafana (`3000`) y Prometheus (`9090`) exponen puertos en desarrollo/evaluación. Los 5 microservicios, PostgreSQL y Redis **no publican puertos al exterior**.
- **Orden de arranque:** `depends_on` con `condition: service_healthy` apoyado en `/health` (liveness) y `/ready` (readiness).

---

## 8. Conceptos transversales

### 8.1 Configuración y descubrimiento

- Cada servicio carga su configuración desde variables de entorno mediante `pydantic-settings` (`app/config.py`), sin credenciales ni URLs fijas en el código (`RT-02`).
- El archivo `.env.example` documenta todas las variables; `.env` está excluido en `.gitignore`.
- El descubrimiento entre servicios usa el DNS interno de Docker Compose (ej. `http://agenda-service:8001`) combinado con *health checks* (`/health` y `/ready`) y etiquetas de Traefik (`RT-03`).

### 8.2 Seguridad: autenticación, autorización y secretos

- **OAuth 2.1 / OIDC (`RT-07`):** Keycloak 26 emite JWT firmados (RS256) y expone el endpoint JWKS en el realm `saludprevia` (importado automáticamente desde `platform/identity/`).
- **Validación en `api-publica`:** Verifica firma contra JWKS, `iss` (emisor), `aud` (audiencia), `exp` (expiración) y *scopes*:
  - `GET /public/v1/ocupacion` exige scope `agenda:read`.
  - `GET /public/v1/autorizaciones/{codigo}` exige scope `eps:read`.
- **Respuestas estándar:** Sin token o token inválido → `401 Unauthorized`; token válido sin *scope* requerido → `403 Forbidden` (`CM-05`).
- **Privacidad (`RNF-A6`):** Las respuestas públicas solo retornan conteos agregados y estado booleano/categorizado de autorización, omitiendo nombres, diagnósticos o documentos en claro.

### 8.3 Observabilidad: métricas, logs y trazas

- **Trazas (`RT-06`):** Instrumentación propia con `opentelemetry-sdk` (`1.45+`), `FastAPIInstrumentor`, `HTTPXClientInstrumentor` y *spans* manuales de dominio (ej. `agenda.buscar_cupos`, `eps.validar_autorizacion`, `citas.persistir_reserva`) exportados por OTLP a **OTel Collector → Tempo**.
- **Logs correlacionados:** Formato JSON estructurado que inyecta `trace_id` y `span_id` en cada línea de log.
- **Métricas RED:** Exportadas vía `/metrics` (formato Prometheus) hacia **Prometheus** y visualizadas en **Grafana** (Tasa de peticiones, Errores 4xx/5xx y Duración p50/p95/p99).

### 8.4 Resiliencia y manejo de errores

- **Timeouts:** Máximo $2{,}0\text{ s}$ en llamadas internas desde `ips-bff`.
- **Retry:** Hasta 2 reintentos con backoff exponencial ($100\text{ ms}$, $300\text{ ms}$) y *jitter* ante errores transitorios (`502/503/ConnectError`).
- **Circuit Breaker:** Abre el circuito tras 3 fallos consecutivos durante una ventana de $15\text{ s}$, pasando a `HALF-OPEN` para probar recuperación.

### 8.5 Persistencia y consistencia de datos

- **Aislamiento:** Un único motor PostgreSQL 17 con 3 esquemas independientes (`agenda`, `eps`, `citas`) y usuarios/permisos separados por servicio.
- **Migraciones:** Versionadas con **Alembic** y ejecutadas al inicio del contenedor (`alembic upgrade head`) (`RT-08`).
- **Consistencia:** Consistencia fuerte dentro de cada servicio y consistencia eventual mediante Redis Streams entre la reserva de la cita y el envío del recordatorio.

---

## 9. Decisiones de arquitectura (Índice de ADRs)

| ID | Título | Estado | Archivo |
| :--- | :--- | :--- | :--- |
| **ADR-001** | Descomposición del dominio SaludPrevia IPS en cinco microservicios | Aceptada | `docs/adr/ADR-001-descomposicion-en-servicios.md` |
| **ADR-002** | Configuración externalizada con pydantic-settings y descubrimiento por DNS interno | Aceptada | `docs/adr/ADR-002-configuracion-y-descubrimiento.md` |
| **ADR-003** | Patrón Circuit Breaker y estrategia de observabilidad con OpenTelemetry | Aceptada | `docs/adr/ADR-003-resiliencia-y-observabilidad.md` |
| **ADR-004** | Modelo de seguridad OAuth 2.1 / OIDC con Keycloak 26 y Edge único con Traefik v3 | Aceptada | `docs/adr/ADR-004-modelo-de-seguridad.md` |
| **ADR-005** | Comunicación asíncrona con Redis 8 Streams y despliegue en Docker Compose v2 | Aceptada | `docs/adr/ADR-005-asincronia-y-despliegue.md` |

---

## 10. Requerimientos de calidad

### 10.1 Árbol de atributos de calidad

- **Seguridad:** Confidencialidad (sin datos clínicos en API pública), Control de acceso (JWT + scopes), Trazabilidad (auditoría 5 años).
- **Desempeño:** Tiempo de respuesta en búsqueda y reserva.
- **Fiabilidad:** Disponibilidad del agendamiento, tolerancia a fallos (Circuit Breaker), recuperabilidad (RTO/RPO).
- **Mantenibilidad / Operabilidad:** Despliegue reproducible, observabilidad end-to-end.

### 10.2 Escenarios de calidad cuantificados

| Escenario | Estímulo | Entorno | Respuesta esperada | Métrica (RNF) |
| :--- | :--- | :--- | :--- | :--- |
| **EC-01 (Latencia)** | Paciente busca cupos filtrados por sede y especialidad. | Hora pico (600 usuarios concurrentes). | Respuesta en edge con cupos reales. | $\le 400\text{ ms}$ p95, $\le 900\text{ ms}$ p99 (`RNF-A1`, `RNF-A3`). |
| **EC-02 (Resiliencia)** | `eps-auth-service` deja de responder. | Operación normal. | `ips-bff` abre el Circuit Breaker y evita cascada de fallos. | Fail-fast $< 50\text{ ms}$ tras apertura (`RT-05`). |
| **EC-03 (Seguridad)** | Cliente externo consulta `/public/v1/ocupacion` sin token o sin scope. | Acceso público vía Traefik. | Rechazo inmediato y registro en log. | `401` / `403`, 0 datos clínicos (`RNF-A6`, `CM-05`). |

### 10.3 Catálogo de SLIs y SLOs

| Servicio / Flujo | SLI (Indicador) | SLO (Objetivo) | Presupuesto de error mensual |
| :--- | :--- | :--- | :--- |
| **Búsqueda de cupos (`ips-bff`)** | Latencia p95 medida en Traefik / Prometheus | $\le 400\text{ ms}$ en el 95 % de peticiones | 5 % de peticiones sobre umbral |
| **Agendamiento (`ips-bff` + cores)** | Disponibilidad de respuestas no-5xx | $\ge 99{,}5\ \%$ mensual (`RNF-A2`) | $3\text{ h } 39\text{ min}$ al mes |
| **API Pública EPS (`api-publica`)** | Tasa de validación JWT correcta y disponibilidad | $\ge 99{,}5\ \%$ mensual | $3\text{ h } 39\text{ min}$ al mes |
| **Consumidor asíncrono (`citas-service`)** | Tiempo de procesamiento desde `XADD` hasta `XACK` | $\le 5\text{ s}$ en el 99 % de eventos | 1 % de eventos con retraso |

---

## 11. Riesgos y deuda técnica

| ID | Riesgo / Deuda técnica | Impacto | Mitigación |
| :--- | :--- | :--- | :--- |
| **RD-01** | Consistencia distribuida entre `citas-service` y `agenda-service` si falla la actualización del cupo tras crear la cita. | Medio / Alto | Compensación explícita en `ips-bff` o reserva atómica mediante evento de compensación. |
| **RD-02** | Consumo de RAM al levantar 10+ contenedores en equipos con poca memoria. | Medio | Definir `mem_limit` ajustados en `docker-compose.yml` para cada servicio y contenedor de observabilidad. |
| **RD-03** | Alcance funcional limitado en `v1.0.0` a flujo principal y API pública (`RF-A5`, `RF-A6`, `RF-A8` modelados). | Bajo | Documentado conforme a la regla de alcance de la Sección 5.2; arquitectura lista para extender en iteraciones futuras. |

---

## 12. Glosario

- **ADR (*Architecture Decision Record*):** Registro corto que documenta una decisión arquitectónica significativa, su contexto y consecuencias.
- **BFF (*Backend for Frontend*):** Servicio compuesto adaptado a las necesidades de una interfaz cliente específica (`ips-bff`).
- **Bounded Context:** Límite explícito de un subdominio donde un modelo y vocabulario aplican de forma consistente (DDD).
- **Circuit Breaker:** Patrón de resiliencia que detiene llamadas hacia un servicio degradado para evitar fallos en cascada.
- **EPS:** Entidad Promotora de Salud en el sistema de salud colombiano.
- **IPS:** Institución Prestadora de Servicios de Salud (en este proyecto, *SaludPrevia IPS*).
- **JWKS (*JSON Web Key Set*):** Conjunto de llaves públicas expuestas por Keycloak para verificar la firma de los tokens JWT.
- **SLI / SLO:** Indicador de Nivel de Servicio (*Service Level Indicator*) y Objetivo de Nivel de Servicio (*Service Level Objective*).
