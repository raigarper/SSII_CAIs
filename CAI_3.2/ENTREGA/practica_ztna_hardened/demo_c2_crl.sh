#!/bin/bash
# Demo apartado c.2: limitacion de la CRL estatica. nginx la carga en memoria al arrancar/recargar:
# un certificado revocado en la PKI sigue siendo aceptado hasta que se recarga el gateway.
# Requiere el entorno endurecido arrancado. Revoca a juan_soporte (usa una PKI desechable: regenerar con ./generar_pki.sh).
cd "$(dirname "$0")"
mkdir -p evidencias_c; LOG=evidencias_c/demo_c2.txt; : > "$LOG"
NGX="/usr/sbin/nginx -p $(pwd) -c $(pwd)/nginx.conf"
peticion() {
  local c; c=$(curl -s -o /dev/null -w '%{http_code}' --cacert pki/root_ca.crt --cert pki/$1.crt --key pki/$1.key https://localhost:8443$2)
  printf '   %s  %-14s GET %-8s -> HTTP %s\n' "$(date +%T)" "$1" "$2" "$c" | tee -a "$LOG"
}
echo "== 1. Estado inicial" | tee -a "$LOG"; peticion juan_soporte /rrhh
echo; echo "== 2. Se revoca a juan en la PKI y se regenera crl.pem, PERO sin recargar nginx" | tee -a "$LOG"
openssl ca -config pki/openssl.cnf -revoke pki/juan_soporte.crt -crl_reason affiliationChanged 2>&1 | grep -E 'Revoking|Database' | tee -a "$LOG"
openssl ca -config pki/openssl.cnf -gencrl -out pki/crl_empleados.pem 2>/dev/null
openssl ca -config pki/openssl.cnf -name CA_root -gencrl -out pki/crl_root.pem 2>/dev/null
cat pki/crl_empleados.pem pki/crl_root.pem > pki/crl.pem
echo "   crl.pem actualizada en disco: $(openssl crl -in pki/crl_empleados.pem -noout -text | grep -c 'Serial Number') certificado(s) revocado(s)" | tee -a "$LOG"
peticion juan_soporte /rrhh
echo "   => VENTANA DE EXPOSICION: el certificado esta revocado pero el gateway aun lo acepta" | tee -a "$LOG"
echo; echo "== 3. nginx -s reload (relee la CRL)" | tee -a "$LOG"
$NGX -s reload; sleep 1
peticion juan_soporte /rrhh
echo; echo "== 4. Ana (no revocada) sigue funcionando" | tee -a "$LOG"; peticion ana_finanzas /rrhh
echo; echo "== 5. Motivo registrado en el log de error" | tee -a "$LOG"
grep -E 'certificate revoked' nginx_error.log | tail -1 | sed 's/^.*\[info\] //' | cut -c1-150 | tee -a "$LOG"
