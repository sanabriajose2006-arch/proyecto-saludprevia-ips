#!/usr/bin/env bash
set -euo pipefail

echo "=== Prueba de Caos (RT-05): Deteniendo eps-auth-service ==="
docker compose stop eps-auth-service

echo "=== Enviando 4 peticiones para abrir el Circuit Breaker ==="
for i in 1 2 3 4; do
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" -X POST "http://localhost/bff/v1/citas" \
    -H "Content-Type: application/json" \
    -d '{"franja_id":"FR-BOG-002","afiliado_documento":"10203040","eps_codigo":"EPS-SANITAS"}')
  echo "Intento $i -> HTTP $STATUS"
done

echo "=== Verificando logs del Circuit Breaker en ips-bff ==="
docker compose logs --tail=15 ips-bff | grep -i "CircuitBreaker" || true

echo "=== Restableciendo eps-auth-service ==="
docker compose start eps-auth-service
echo "Esperando 16s para ventana HALF-OPEN -> CLOSED..."
sleep 16

curl -sf -X POST "http://localhost/bff/v1/citas" \
  -H "Content-Type: application/json" \
  -d '{"franja_id":"FR-BOG-002","afiliado_documento":"10203040","eps_codigo":"EPS-SANITAS"}'
echo ""
echo "=== Circuito cerrado y flujo recuperado ==="
