# Entregable E1 (Semana 2) — Arquitectura Objetivo: Contexto y Contenedores

**Estudiante:** José Luis Pineda Sanabria

## 1. Delimitación de Bounded Contexts
1. **Agenda y Capacidad** → `agenda-service` (Core)
2. **Afiliación y Autorizaciones EPS** → `eps-auth-service` (Core)
3. **Gestión de Citas y Auditoría** → `citas-service` (Core)
4. **Experiencia de Agendamiento** → `ips-bff` (Compuesto / BFF)
5. **Exposición B2B EPS** → `api-publica` (API Externa)

## 2. Referencias a artefactos de la semana
- Diagramas C4 Nivel 1 y Nivel 2: `docs/diagramas/c4-01-contexto.*` y `docs/diagramas/c4-02-contenedores.*`
- Decisión arquitectónica: `docs/adr/ADR-001-descomposicion-en-servicios.md`
