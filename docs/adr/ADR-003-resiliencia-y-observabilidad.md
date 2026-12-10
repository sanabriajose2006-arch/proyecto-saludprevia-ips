# ADR-003: Patrón Circuit Breaker y estrategia de observabilidad con OpenTelemetry

## Estado
Aceptada

## Fecha
2026-11-16

## Contexto
En el flujo principal de agendamiento, `ips-bff` depende de `eps-auth-service` para validar la vigencia del afiliado y su autorización. Si `eps-auth-service` se degrada o cae, las peticiones acumuladas pueden agotar conexiones y tumbar el BFF completo, violando la disponibilidad mensual del 99,5 % (`RNF-A2`). Asimismo, el sistema requiere trazas distribuidas visibles que atraviesen el edge, el servicio compuesto y al menos dos servicios *core*, con `trace_id` correlacionado en logs y métricas RED (`RT-06`).

## Decisión
Usaremos un **Circuit Breaker** acompañado de **Retry con backoff exponencial y jitter** y **Timeouts acotados** en `ips-bff` para proteger las llamadas a `eps-auth-service`; y usaremos **OpenTelemetry SDK 1.45** con instrumentación propia (manual + automática), exportando trazas vía OTLP hacia **OTel Collector → Tempo**, métricas `/metrics` hacia **Prometheus** y tableros en **Grafana**.

## Alternativas consideradas
- **Solo timeouts largos sin Circuit Breaker:**
  - *Ventajas:* implementación trivial en `httpx`.
  - *Desventajas:* cada nueva petición sigue esperando el timeout completo cuando el servicio vecino está caído, degradando la latencia p95 y saturando el BFF.
  - *Motivo de descarte:* no evita fallos en cascada ni cumple `RT-05`.
- **Jaeger todo-en-uno en lugar de OTel Collector + Tempo:**
  - *Ventajas:* despliegue en un solo contenedor para trazas.
  - *Desventajas:* menor integración nativa con el ecosistema de Grafana para cruzar métricas Prometheus y trazas en una misma interfaz.
  - *Motivo de descarte:* Grafana + Tempo + Prometheus unifica métricas y trazas en un único panel operativo.

## Consecuencias
- **Más fácil:** diagnosticar latencias y errores entre 4+ servicios mediante `trace_id` único y demostrar en vivo la apertura/cierre del circuito ante fallos controlados.
- **Más difícil:** mantener la propagación de encabezados `traceparent` en cada cliente HTTP y en los mensajes asíncronos de Redis Streams.
- **Pendiente / Negativos aceptados:** mayor consumo de RAM en desarrollo por ejecutar OTel Collector, Tempo, Prometheus y Grafana simultáneamente.
