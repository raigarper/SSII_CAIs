ENTREGA CAI 3 - PARTE 2 (ZTNA & mTLS) - Security Team 2 (ST-2)
Raimundo Garcia Perez, Konstantinos Peridis, Luis Alarcon Conradi

CONTENIDO
  ST-2-CAI3-Parte2.pdf          Informe (5 paginas): auditoria, remediacion (a), matriz antes/despues (b), consultas (c).
  practica_ztna_hardened/       Proyecto completo corregido (ver Leeme.txt). practica_ztna_hardened.zip incluye ademas el informe.
  evidencias/
    auditoria/hallazgos.md      Anexo I   - 12 hallazgos con fichero:linea, evidencia y correccion.
    pruebas_antes/              Anexo II  - 19 pruebas sobre el codigo ORIGINAL (TSV, cuerpos HTTP, logs nginx/backends, cert/CRL).
    pruebas_despues/            Anexo II  - mismas 19 pruebas sobre el endurecido + resultado_verificacion.md (matriz) + matriz.json.
    ejercicio_c/                Anexo III - demo_c1 (roles), demo_c2 (CRL estatica), demo_defensa_emisor.
    scripts/                    Anexo IV  - pruebas_matriz.sh, construir_matriz.py, generar_informe.py.
  evidencias.zip                Copia comprimida de evidencias/.

REPRODUCCION: copiar practica_ztna_hardened/ a una VM Linux y seguir Leeme.txt. Regenerar la matriz y el informe:
  python3 evidencias/scripts/construir_matriz.py && python3 evidencias/scripts/generar_informe.py

ENTORNO DE PRUEBAS: VM Ubuntu 22.04 (nginx 1.18.0, OpenSSL 3.0.2, Python 3.10). Sin cambios en puertos 8443/8001/8002 ni en
los nombres de los ficheros de ./pki/. Cambios de portabilidad en el original para poder ejecutarlo en nginx 1.18 (opcion -e de
nginx inexistente) documentados como ZT-12.
