# ADR-001: Descomposición del dominio SaludPrevia IPS en cinco microservicios

## Estado
Aceptada

## Fecha
2026-10-19

## Contexto
SaludPrevia IPS requiere unificar la agenda de seis sedes (cinco en Bogotá y una en Soacha) para 180.000 afiliados a cuatro EPS. El sistema debe soportar 600 usuarios concurrentes en hora pico con latencia de búsqueda $\le 400\text{ ms}$ p95 (`RNF-A1`, `RNF-A3`), validar afiliación y autorizaciones ante las EPS, mantener auditoría inmutable de citas por 5 años (`RNF-A4`) y exponer una API pública segura sin datos clínicos (`RNF-A6`). Además, las restricciones técnicas del proyecto exigen al menos tres servicios *core*, un servicio compuesto o BFF y un servicio API de exposición externa (`RT-01`), cada uno con su propio esquema de datos y sin tablas compartidas.

## Decisión
Usaremos una descomposición por *Bounded Contexts* en **cinco microservicios independientes** con esquemas aislados en PostgreSQL 17:
1. `agenda-service` (**Core**): gestión de sedes, profesionales y cupos disponibles.
2. `eps-auth-service` (**Core**): validación de afiliados y autorizaciones vigentes.
3. `citas-service` (**Core**): creación y ciclo de vida de citas, auditoría inmutable y eventos de notificación.
4. `ips-bff` (**Compuesto / BFF**): orquestación del flujo de búsqueda y reserva para el canal web/móvil.
5. `api-publica` (**API externa**): exposición B2B para las EPS con proyección estricta sin datos clínicos.

## Alternativas consideradas
- **Monolito modular en un único servicio FastAPI:**
  - *Ventajas:* menor sobrecarga de red, transacciones ACID locales y despliegue más simple.
  - *Desventajas:* no permite escalado independiente entre lecturas de agenda y validación EPS, ni cumple el requisito `RT-01` de al menos cuatro microservicios separados.
  - *Motivo de descarte:* incumple `RT-01` y mezcla el perímetro público de las EPS con la lógica interna de citas.
- **Granularidad extrema (un microservicio por entidad: sedes, médicos, pacientes, citas, auditoría, notificaciones):**
  - *Ventajas:* aislamiento máximo por tabla.
  - *Desventajas:* introduce latencia excesiva por múltiples saltos HTTP (amenazando el p95 $\le 400\text{ ms}$ de `RNF-A1`) y eleva innecesariamente la complejidad operativa para un equipo individual.
  - *Motivo de descarte:* sobreingeniería que degrada latencia y mantenibilidad.

## Consecuencias
- **Más fácil:** escalar `agenda-service` independientemente en hora pico, aislar la API pública de datos clínicos sensibles y asignar responsabilidades claras por servicio.
- **Más difícil:** mantener consistencia entre la reserva en `citas-service` y la ocupación del cupo en `agenda-service` sin transacciones distribuidas 2PC.
- **Pendiente / Negativos aceptados:** se acepta la latencia adicional de comunicación HTTP interna entre `ips-bff` y los servicios *core*, mitigada mediante conexiones persistentes y diseño *stateless*.
