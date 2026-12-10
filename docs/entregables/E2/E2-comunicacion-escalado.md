# Entregable E2 (Semana 3) — Flujo Principal, Comunicación y Escalado

**Estudiante:** José Luis Pineda Sanabria

## 1. Matriz de modos de comunicación

| Origen | Destino | Modo | Protocolo | Justificación |
| :--- | :--- | :--- | :--- | :--- |
| Cliente | `ips-bff` (vía Traefik) | Síncrono | HTTP/REST | El usuario espera confirmación inmediata de disponibilidad y reserva (`RNF-A1`). |
| `ips-bff` | `agenda-service` | Síncrono | HTTP/REST | Lectura en tiempo real de cupos disponibles. |
| `ips-bff` | `eps-auth-service` | Síncrono (con CB + Retry) | HTTP/REST | Validación obligatoria de autorización antes de confirmar la cita (`RF-A3`). |
| `ips-bff` | `citas-service` | Síncrono | HTTP/REST | Persistencia atómica de la reserva y retorno de identificador de cita. |
| `citas-service` | `recordatorios-worker` | Asíncrono | Redis 8 Streams | Desacopla el envío de recordatorios para no penalizar la latencia p95 (`RF-A4`, `RT-09`). |

## 2. Cálculo de disponibilidad compuesta (cadena síncrona)
Para la cadena en serie `Traefik` ($99{,}9\ \%$) → `ips-bff` ($99{,}9\ \%$) → `agenda-service` ($99{,}8\ \%$) → `eps-auth-service` ($99{,}8\ \%$) → `citas-service` ($99{,}8\ \%$):
- Disponibilidad compuesta sin mitigación: $0{,}999 \times 0{,}999 \times 0{,}998^3 \approx 99{,}2\ \%$ (por debajo del $99{,}5\ \%$ exigido por `RNF-A2`).
- **Mitigación:** réplicas horizontales en `ips-bff` y *core*, *Circuit Breaker* + *Retry* hacia `eps-auth-service` y desacoplamiento asíncrono de notificaciones en Redis Streams.

## 3. Estrategia de escalado (Cubo X, Y, Z)
- **Eje X (Clonación horizontal):** réplicas *stateless* de `ips-bff`, `agenda-service` y `api-publica` detrás de Traefik para absorber picos de 600 usuarios (`RNF-A3`).
- **Eje Y (Descomposición funcional):** separación en 5 microservicios por *Bounded Context*.
- **Eje Z (Particionamiento de datos):** índices y futuro particionamiento por `sede_id` y rango de fecha en `franjas_cupo` y `citas`.
