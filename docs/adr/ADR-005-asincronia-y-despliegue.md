# ADR-005: Comunicación asíncrona con Redis 8 Streams y despliegue en Docker Compose v2

## Estado
Aceptada

## Fecha
2026-11-30

## Contexto
Al reservar una cita médica, el sistema debe enviar recordatorios sin bloquear la respuesta síncrona al usuario (`RF-A4`, `RNF-A1`) y garantizar idempotencia en el procesamiento de eventos (`RT-09`). Al mismo tiempo, todo el sistema distribuido (5 microservicios, PostgreSQL 17, bróker, Traefik, Keycloak y stack de observabilidad) debe levantarse desde un clon limpio con un solo comando sin intervención manual (`RT-10`, `CM-01`).

## Decisión
Usaremos **Redis 8 Streams** (con *Consumer Groups* `XADD` / `XREADGROUP` / `XACK` y tabla `eventos_procesados` en PostgreSQL) para la comunicación asíncrona de eventos de citas, y **Docker Compose v2** con `Dockerfile` multi-etapa por servicio y *health checks* condicionales (`depends_on: condition: service_healthy`) para la orquestación del despliegue local reproducible.

## Alternativas consideradas
- **RabbitMQ como bróker AMQP:**
  - *Ventajas:* enrutamiento avanzado por *exchanges* y colas *dead-letter* nativas.
  - *Desventajas:* mayor consumo de memoria/CPU (Erlang VM) y tiempo de arranque más lento en entornos locales con muchos contenedores.
  - *Motivo de descarte:* Redis 8 Streams es más liviano, arranca en menos de 2 segundos y satisface `RT-09` con persistencia de stream y grupos de consumidores.
- **Despliegue exclusivo en Kubernetes (Kind / Minikube) o nube externa (Render):**
  - *Ventajas:* autoescalado nativo en clúster.
  - *Desventajas:* rompe la portabilidad inmediata en cualquier equipo evaluador sin configuración previa de clúster y no sustituye el `docker-compose.yml` obligatorio (FAQ #2 del proyecto).
  - *Motivo de descarte:* Docker Compose v2 es el mecanismo obligatorio de verificación en la sustentación.

## Consecuencias
- **Más fácil:** levantar el entorno completo en menos de 5 minutos con `cp .env.example .env && docker compose up -d`, y demostrar la idempotencia del consumidor en `citas-service`.
- **Más difícil:** gestionar manualmente el reintento de mensajes pendientes (*Pending Entries List*) si un consumidor falla antes de hacer `XACK`.
- **Pendiente / Negativos aceptados:** para volúmenes masivos multi-región a futuro se podría migrar a Kafka o RabbitMQ sin cambiar el contrato de eventos de dominio.
