# ADR-002: Configuración externalizada con pydantic-settings y descubrimiento por DNS interno

## Estado
Aceptada

## Fecha
2026-11-02

## Contexto
La arquitectura consta de cinco microservicios, un proveedor OIDC, un bróker de mensajes y una base de datos ejecutándose en contenedores Docker. Las credenciales de base de datos, URLs de servicios vecinos y parámetros de entorno no pueden quedar escritos en el código fuente (`RT-02`), y los servicios deben localizarse por nombre lógico sin direcciones IP fijas (`RT-03`), exponiendo además sondas de vida (`/health`) y disponibilidad (`/ready`).

## Decisión
Usaremos **`pydantic-settings`** en cada microservicio para inyectar toda la configuración desde variables de entorno (`.env` local a partir de `.env.example` versionado), combinado con **descubrimiento por DNS interno de Docker Compose** y verificación de estado mediante endpoints `/health` (liveness) y `/ready` (readiness).

## Alternativas consideradas
- **HashiCorp Consul como *Service Registry* y almacén KV externo:**
  - *Ventajas:* registro dinámico explícito, soporte multi-host y recarga en caliente de configuración.
  - *Desventajas:* añade un contenedor adicional con configuración de clúster/agente, aumenta el consumo de memoria y duplica la función de resolución que ya ofrece la red privada de Docker Compose.
  - *Motivo de descarte:* complejidad operativa innecesaria para un despliegue reproducible en Docker Compose v2.
- **Spring Cloud Config / servicio dedicado de configuración HTTP:**
  - *Ventajas:* centralización en un endpoint único.
  - *Desventajas:* introduce un punto único de fallo adicional al arranque y requiere clientes específicos fuera del ecosistema estándar de Python 3.13 / Pydantic 2.14.
  - *Motivo de descarte:* menor simplicidad frente a variables de entorno tipadas con `pydantic-settings`.

## Consecuencias
- **Más fácil:** arrancar todo el sistema con un solo comando (`docker compose up -d`), validar tipos de variables al inicio del proceso y evitar secretos en Git.
- **Más difícil:** los cambios de configuración requieren reiniciar el contenedor afectado para recargar variables de entorno.
- **Pendiente / Negativos aceptados:** en una futura migración a Kubernetes se deberá mapear `.env` a `ConfigMaps` y `Secrets` manteniendo intacto el código de `app/config.py`.
