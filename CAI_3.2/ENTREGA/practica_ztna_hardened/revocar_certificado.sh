#!/bin/bash
# Revoca un certificado de empleado y republica la CRL.  Uso: ./revocar_certificado.sh <nombre> [motivo]
# Ej.: ./revocar_certificado.sh pedro_despedido affiliationChanged
# nginx solo lee la CRL al arrancar o recargar: si esta en marcha, se recarga (sin cortar conexiones).
set -e
NOMBRE="${1:?uso: $0 <nombre_certificado> [motivo]}"
MOTIVO="${2:-unspecified}"
[ -f "pki/${NOMBRE}.crt" ] || { echo "No existe pki/${NOMBRE}.crt"; exit 1; }

openssl ca -config pki/openssl.cnf -revoke "pki/${NOMBRE}.crt" -crl_reason "$MOTIVO" 2>&1 | grep -v '^Using configuration' || true

# CRL de la Sub-CA de empleados (revocaciones de usuarios) + CRL de la Root (sobre las sub-CA).
# nginx aplica X509_V_FLAG_CRL_CHECK_ALL: necesita una CRL por cada emisor de la cadena.
openssl ca -config pki/openssl.cnf -gencrl -out pki/crl_empleados.pem 2>/dev/null
openssl ca -config pki/openssl.cnf -name CA_root -gencrl -out pki/crl_root.pem 2>/dev/null
cat pki/crl_empleados.pem pki/crl_root.pem > pki/crl.pem

echo "-> CRL publicada (pki/crl.pem). Certificados revocados:"
grep '^R' pki/demoCA/index.txt | awk -F'\t' '{print "   serial " $4 "  " $6}' || true

if [ -f nginx.pid ] && kill -0 "$(cat nginx.pid)" 2>/dev/null; then
  /usr/sbin/nginx -p "$(pwd)" -c "$(pwd)/nginx.conf" -s reload && echo "-> nginx recargado: la revocacion ya es efectiva."
fi
