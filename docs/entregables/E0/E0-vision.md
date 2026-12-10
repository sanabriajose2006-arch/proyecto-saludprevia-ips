# Entregable E0 (Semana 1) — Visión y Conformación

**Estudiante (Individual):** José Luis Pineda Sanabria  
**Dominio elegido:** Opción A — Plataforma de agendamiento y gestión de citas médicas (*SaludPrevia IPS*)

## 1. Problema
SaludPrevia IPS opera 6 sedes (5 en Bogotá, 1 en Soacha) con 180.000 afiliados a 4 EPS. Las agendas locales aisladas con consolidación nocturna producen sobrecupo, citas duplicadas y un 23 % de inasistencia.

## 2. Usuarios y alcance
- **Pacientes / Recepción:** consulta de disponibilidad y reserva de citas sin solapamientos.
- **EPS contratantes:** consulta vía API pública de ocupación agregada y estado de autorizaciones (sin datos clínicos, Ley 1581 de 2012).
- **Alcance de implementación (`v1.0.0`):** flujo principal completo (búsqueda → validación EPS → reserva → notificación asíncrona) y API pública segura; los demás RF quedan modelados en `docs/arquitectura.md`.

## 3. Supuestos y restricciones
- Stack obligatorio: Python 3.13, FastAPI 0.151, PostgreSQL 17, Redis 8 Streams, Traefik v3, Keycloak 26, OpenTelemetry, Docker Compose v2.
- Despliegue reproducible 100 % local mediante un único comando.

## 4. Diagnóstico inicial de atributos de calidad
Priorización inicial derivada de `RNF-A1`–`RNF-A6`: (1) Seguridad y privacidad, (2) Latencia ($\le 400\text{ ms}$ p95), (3) Disponibilidad ($99{,}5\ \%$), (4) Concurrencia (600 usuarios pico), (5) Auditoría inmutable (5 años).
