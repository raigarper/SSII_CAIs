#!/bin/bash
# Arranca microservicios (solo loopback) y gateway nginx. Compatible con nginx 1.18 (sin la opcion -e).
cd "$(dirname "$0")"
pkill -f "python3 backend_rrhh.py" 2>/dev/null || true
pkill -f "python3 backend_finanzas.py" 2>/dev/null || true
/usr/sbin/nginx -p "$(pwd)" -c "$(pwd)/nginx.conf" -s stop 2>/dev/null || true

# [FIX-NGX-5] Secreto compartido gateway<->backends (se crea una vez; permisos 600)
umask 077
mkdir -p secrets
if [ ! -s secrets/gateway_token.txt ]; then
  openssl rand -hex 32 > secrets/gateway_token.txt
fi
TOKEN="$(cat secrets/gateway_token.txt)"
printf 'proxy_set_header X-Gateway-Token "%s";\n' "$TOKEN" > secrets/gateway_token.conf

GATEWAY_TOKEN="$TOKEN" python3 backend_rrhh.py > rrhh.log 2>&1 &
GATEWAY_TOKEN="$TOKEN" python3 backend_finanzas.py > finanzas.log 2>&1 &
sleep 1
/usr/sbin/nginx -t -p "$(pwd)" -c "$(pwd)/nginx.conf" || { echo "Configuracion de nginx invalida"; exit 1; }
/usr/sbin/nginx -p "$(pwd)" -c "$(pwd)/nginx.conf"

echo "-> Entorno ZTNA arrancado"
echo "   - Gateway Nginx en https://localhost:8443"
echo "   - Ejecuta 'python3 cliente_ztna.py' para iniciar las pruebas."
