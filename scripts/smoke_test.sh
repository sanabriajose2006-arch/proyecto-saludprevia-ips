#!/usr/bin/env bash
set -euo pipefail

echo "=== 1. Verificando que puertos internos NO están expuestos (RT-04) ==="
if curl -sf http://localhost:8001/health >/dev/null 2>&1; then
  echo "ERROR: agenda-service expone puerto al host"
  exit 1
fi
echo "OK: Acceso directo bloqueado"

echo "=== 2. Consultando cupos vía Edge (Traefik -> ips-bff -> agenda-service) ==="
curl -sf "http://localhost/bff/v1/cupos?sede_id=bogota-norte" | head -c 300
echo ""

echo "=== 3. Reservando cita (flujo completo + evento asíncrono Redis Streams) ==="
curl -sf -X POST "http://localhost/bff/v1/citas" \
  -H "Content-Type: application/json" \
  -d '{"franja_id":"FR-BOG-001","afiliado_documento":"10203040","eps_codigo":"EPS-SANITAS"}'
echo ""

echo "=== 4. Probando seguridad en API Pública (401 sin token) ==="
CODE_401=$(curl -s -o /dev/null -w "%{http_code}" "http://localhost/public/v1/ocupacion")
echo "HTTP sin token: $CODE_401"
test "$CODE_401" = "401"

echo "=== 5. Obteniendo token en Keycloak (scope agenda:read) y consultando ==="
TOKEN=$(curl -sf -X POST "http://localhost:8081/realms/saludprevia/protocol/openid-connect/token" \
  -d "grant_type=client_credentials" \
  -d "client_id=eps-client" \
  -d "client_secret=eps-client-secret-2026" \
  -d "scope=agenda:read" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

curl -sf -H "Authorization: Bearer $TOKEN" "http://localhost/public/v1/ocupacion"
echo ""
echo "=== Smoke test completado exitosamente ==="
