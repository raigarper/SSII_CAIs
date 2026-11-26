#!/bin/bash
# Demo apartado c.1: cambiar el rol de un empleado SIN tocar su certificado.
# Requiere el entorno endurecido arrancado (./arrancar_entorno.sh). Genera evidencias_c/demo_c1.txt
cd "$(dirname "$0")"
mkdir -p evidencias_c; LOG=evidencias_c/demo_c1.txt; : > "$LOG"
NGX="/usr/sbin/nginx -p $(pwd)"
peticion() {  # $1=identidad $2=ruta
  local c; c=$(curl -s -o /dev/null -w '%{http_code}' --cacert pki/root_ca.crt --cert pki/$1.crt --key pki/$1.key https://localhost:8443$2)
  printf '   %-14s GET %-10s -> HTTP %s\n' "$1" "$2" "$c" | tee -a "$LOG"
}
echo "# Gateway con politica de roles externa (nginx_rbac.conf + rbac/roles.map)" | tee -a "$LOG"
cp rbac/roles.map rbac/roles.map.orig
$NGX -c "$(pwd)/nginx.conf" -s stop 2>/dev/null; sleep 1
$NGX -c "$(pwd)/nginx_rbac.conf" 2>/dev/null
echo "Serie de los certificados (no cambian durante la demo):" | tee -a "$LOG"
for u in ana_finanzas juan_soporte; do echo "   $u serial=$(openssl x509 -in pki/$u.crt -noout -serial) sha1=$(openssl x509 -in pki/$u.crt -noout -fingerprint -sha1 | cut -d= -f2)" | tee -a "$LOG"; done

echo; echo "== Estado inicial: roles.map  (ana=finanzas, juan=soporte)" | tee -a "$LOG"
peticion ana_finanzas /finanzas; peticion juan_soporte /finanzas

echo; echo "== Cambio de departamento: ana -> soporte, juan -> finanzas (solo se edita rbac/roles.map + reload)" | tee -a "$LOG"
printf 'ana.garcia   soporte;\njuan.perez   finanzas;\n' > rbac/roles.map
$NGX -c "$(pwd)/nginx_rbac.conf" -s reload; sleep 1
peticion ana_finanzas /finanzas; peticion juan_soporte /finanzas

echo; echo "== Baja de rol: juan sin entrada en roles.map (minimo privilegio por defecto)" | tee -a "$LOG"
printf 'ana.garcia   soporte;\n' > rbac/roles.map
$NGX -c "$(pwd)/nginx_rbac.conf" -s reload; sleep 1
peticion juan_soporte /finanzas; peticion juan_soporte /rrhh

echo; echo "== Restauracion" | tee -a "$LOG"
mv rbac/roles.map.orig rbac/roles.map
$NGX -c "$(pwd)/nginx_rbac.conf" -s stop; sleep 1
$NGX -c "$(pwd)/nginx.conf" 2>/dev/null
echo "   gateway original (OU) restaurado" | tee -a "$LOG"
