# Entregable E4 (Semana 5) — Diseño del Edge y Contrato API Pública

**Estudiante:** José Luis Pineda Sanabria

## 1. Diseño del Edge (Traefik v3)
- Único punto de entrada en el puerto `80` (`RT-04`).
- Enrutamiento dinámico por prefijos:
  - `/bff/*` → `ips-bff:8000`
  - `/public/*` → `api-publica:8004`
- Los servicios internos (`agenda-service`, `eps-auth-service`, `citas-service`, `ips-bff`, `api-publica`) no publican puertos al host.

## 2. Rol del BFF (`ips-bff`)
Agrega llamadas a `agenda-service`, `eps-auth-service` y `citas-service` en un único endpoint `POST /bff/v1/citas` y `GET /bff/v1/cupos`, reduciendo la cantidad de peticiones desde el cliente web/móvil.

## 3. Contrato de la API Pública
- Especificación OpenAPI 3.1 versionada en `api/openapi.yaml` para `api-publica` (`/public/v1/ocupacion` y `/public/v1/autorizaciones/{codigo}`).
