# -*- coding: utf-8 -*-
"""Construye la Matriz de Verificacion (antes/despues) a partir de los TSV generados por pruebas_matriz.sh.
Salida: evidencias/pruebas_despues/resultado_verificacion.md y matriz.json (lo consume generar_informe.py)."""
import csv, json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # .../ENTREGA/evidencias
ANTES = os.path.join(BASE, "pruebas_antes", "evidencias_antes", "resultados_antes.tsv")
DESPUES = os.path.join(BASE, "pruebas_despues", "evidencias_despues", "resultados_despues.tsv")

# Resultado esperado tras el hardening + mecanismo que lo provoca (todo verificable en los logs)
ESPERADO = {
 "T01": ("DENEGADO", "ssl_verify_client on (sin certificado)"),
 "T02": ("DENEGADO", "ssl_verify_client on (sin certificado)"),
 "T03": ("PERMITIDO", "Empleado activo valido"),
 "T04": ("PERMITIDO", "OU=Finanzas autorizado"),
 "T05": ("PERMITIDO", "Empleado activo valido"),
 "T06": ("DENEGADO", "Autorizacion por OU: Soporte no accede a Finanzas (403)"),
 "T07": ("DENEGADO", "CRL: certificate revoked"),
 "T08": ("DENEGADO", "CRL: certificate revoked"),
 "T09": ("DENEGADO", "Cadena de Dispositivos no confiada"),
 "T10": ("DENEGADO", "Cadena de Dispositivos no confiada"),
 "T11": ("DENEGADO", "Certificado ajeno a la PKI"),
 "T12": ("DENEGADO", "Certificado ajeno a la PKI"),
 "T13": ("DENEGADO", "IoT con cadena: TLS la rechaza (sin CRL de su Sub-CA); filtro de emisor como 2.ª barrera"),
 "T14": ("DENEGADO", "IoT con cadena: TLS la rechaza (sin CRL de su Sub-CA); filtro de emisor como 2.ª barrera"),
 "T15": ("DENEGADO", "Backend 127.0.0.1 + token de gateway (403)"),
 "T16": ("DENEGADO", "Backend 127.0.0.1 + token de gateway (403)"),
 "T17": ("DENEGADO", "Token de gateway: X-Client-DN forjado ignorado (403)"),
 "T18": ("PERMITIDO", "Cabecera forjada pisada por el gateway (DN real = juan)"),
 "T19": ("DENEGADO", "Autorizacion por OU (403) pese a cabecera forjada"),
}

def leer(p):
    with open(p, encoding="utf-8", newline="") as f:
        return {r["ID"]: r for r in csv.DictReader(f, delimiter="\t")}

a, d = leer(ANTES), leer(DESPUES)
filas, fallos = [], []
for tid in sorted(a):
    esp, mec = ESPERADO[tid]
    ok = d[tid]["Resultado"] == esp
    if not ok:
        fallos.append(tid)
    filas.append({"id": tid, "identidad": a[tid]["Identidad"], "objetivo": a[tid]["Objetivo"],
                  "http_antes": a[tid]["HTTP"], "res_antes": a[tid]["Resultado"],
                  "http_despues": d[tid]["HTTP"], "res_despues": d[tid]["Resultado"],
                  "esperado": esp, "ok": ok, "mecanismo": mec,
                  "corrige": a[tid]["Resultado"] != esp})

n_fallos_antes = sum(1 for f in filas if f["res_antes"] != f["esperado"])
resumen = {"total": len(filas), "incorrectas_antes": n_fallos_antes,
           "incorrectas_despues": len(fallos), "fallos": fallos}

with open(os.path.join(BASE, "pruebas_despues", "matriz.json"), "w", encoding="utf-8") as f:
    json.dump({"filas": filas, "resumen": resumen}, f, ensure_ascii=False, indent=1)

md = ["# Matriz de Verificación — CAI 3 Parte 2 (ZTNA + mTLS)\n",
      f"Pruebas ejecutadas con `pruebas_matriz.sh` sobre el entorno original (*antes*) y el endurecido (*después*).\n",
      f"**Resultado:** {resumen['total']} pruebas; comportamiento incorrecto **antes: {n_fallos_antes}/{resumen['total']}**, "
      f"**después: {resumen['incorrectas_despues']}/{resumen['total']}**.\n",
      "| ID | Identidad | Objetivo | Antes (HTTP) | Después (HTTP) | Esperado | ¿Cumple? | Mecanismo |",
      "|---|---|---|---|---|---|---|---|"]
for f in filas:
    md.append(f"| {f['id']} | {f['identidad']} | {f['objetivo']} | {f['res_antes']} ({f['http_antes']}) | "
              f"{f['res_despues']} ({f['http_despues']}) | {f['esperado']} | {'✅' if f['ok'] else '❌'} | {f['mecanismo']} |")
with open(os.path.join(BASE, "pruebas_despues", "resultado_verificacion.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(md) + "\n")
print(json.dumps(resumen, ensure_ascii=False))
