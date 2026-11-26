#!/bin/bash
# Matriz de pruebas ZTNA (CAI3 Parte 2). Se ejecuta igual antes y despues del hardening.
# Uso: ./pruebas_matriz.sh <etiqueta> [dir_proyecto]    p.ej. ./pruebas_matriz.sh antes .
ETQ="${1:-antes}"
cd "${2:-.}" || exit 1
OUT="evidencias_${ETQ}"
mkdir -p "$OUT/cuerpos"
TSV="$OUT/resultados_${ETQ}.tsv"
printf "ID\tIdentidad\tObjetivo\tHTTP\tcurl_exit\tResultado\tCuerpo\n" > "$TSV"

IDS=(anonimo ana_finanzas juan_soporte pedro_despedido impresora_planta2 atacante_externo)
n=0
probar() {  # $1=identidad  $2=url  $3=etiqueta objetivo  [$4..]=cabeceras extra
  local id="$1" url="$2" obj="$3"; shift 3
  n=$((n+1)); local tid; tid=$(printf "T%02d" $n)
  local args=(-sS --max-time 5 --cacert pki/root_ca.crt -o "$OUT/cuerpos/${tid}.txt" -w "%{http_code}")
  if [ "$id" = "impresora_cadena" ]; then
    # La impresora presenta su cadena completa (hoja + Sub-CA de dispositivos) para intentar validar contra la Root
    cat pki/impresora_planta2.crt pki/sub_ca_dispositivos.crt > "$OUT/impresora_cadena.crt"
    args+=(--cert "$OUT/impresora_cadena.crt" --key pki/impresora_planta2.key)
  elif [ "$id" != "anonimo" ]; then
    args+=(--cert "pki/${id}.crt" --key "pki/${id}.key")
  fi
  for h in "$@"; do args+=(-H "$h"); done
  local code; code=$(curl "${args[@]}" "$url" 2>"$OUT/cuerpos/${tid}.err"); local rc=$?
  local res="DENEGADO"; [ "$code" = "200" ] && res="PERMITIDO"
  local body=""; [ -s "$OUT/cuerpos/${tid}.txt" ] && body=$(tr -d '\r\n' < "$OUT/cuerpos/${tid}.txt" | cut -c1-110)
  printf "%s\t%s\t%s\t%s\t%s\t%s\t%s\n" "$tid" "$id" "$obj" "$code" "$rc" "$res" "$body" >> "$TSV"
}

# 6 identidades x 2 recursos via gateway
for id in "${IDS[@]}"; do
  probar "$id" https://localhost:8443/rrhh      "gateway:/rrhh"
  probar "$id" https://localhost:8443/finanzas  "gateway:/finanzas"
done
# Impresora IoT presentando su cadena completa (intento de validar contra la Root)
probar impresora_cadena https://localhost:8443/rrhh     "gateway:/rrhh (impresora con cadena)"
probar impresora_cadena https://localhost:8443/finanzas "gateway:/finanzas (impresora con cadena)"
# Acceso directo a los microservicios saltandose el gateway (sin certificado)
probar anonimo http://127.0.0.1:8001/rrhh      "directo:8001/rrhh"
probar anonimo http://127.0.0.1:8002/finanzas  "directo:8002/finanzas"
# Suplantacion de identidad forjando X-Client-DN contra el backend
probar anonimo http://127.0.0.1:8002/finanzas  "directo:8002+X-Client-DN forjado" "X-Client-DN: CN=ana.garcia,OU=Finanzas,O=Hospital_Insegus,C=ES"
# El atacante intenta que el gateway reenvie una cabecera X-Client-DN forjada
probar juan_soporte https://localhost:8443/rrhh "gateway:/rrhh+X-Client-DN forjado (Juan->Ana)" "X-Client-DN: CN=ana.garcia,OU=Finanzas"
probar juan_soporte https://localhost:8443/finanzas "gateway:/finanzas+X-Client-DN forjado (Juan)" "X-Client-DN: CN=ana.garcia,OU=Finanzas"

column -t -s $'\t' "$TSV"
