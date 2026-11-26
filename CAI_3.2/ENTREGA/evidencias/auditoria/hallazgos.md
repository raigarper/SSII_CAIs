# Hallazgos de la auditoría — CAI 3 Parte 2 (ZTNA + mTLS), Hospital_Insegus

Código auditado: `practica_ztna` original (líneas referidas a ese código). Todas las pruebas se ejecutaron
en una VM Ubuntu 22.04 (nginx 1.18.0, OpenSSL 3.0.2, Python 3.10). Pruebas: `evidencias/pruebas_antes/`.

| ID | Sev. | Hallazgo | Ubicación (original) | Evidencia (antes) | Corrección | Prueba (después) |
|---|---|---|---|---|---|---|
| ZT-01 | CRÍTICA | mTLS no obligatorio: el gateway no pide certificado, cualquier anónimo entra | `nginx.conf:20` `ssl_verify_client off` | T01, T02: HTTP 200 sin certificado | `ssl_verify_client on` | T01, T02: 400 |
| ZT-02 | CRÍTICA | Se confía en todas las CAs (incluida la Sub-CA de dispositivos y cualquier cert que llegue a la Root); la impresora IoT entra. Con `verify off` incluso el autofirmado del atacante | `nginx.conf:21` `todas_las_cas.crt`; `generar_pki.sh:112` | T09–T12: 200 | `ssl_client_certificate chain_empleados.crt` + filtro por emisor (`$ssl_client_i_dn`) | T09–T14: 400 |
| ZT-03 | CRÍTICA | Revocación inexistente: `ssl_crl` comentado, y el cert del empleado despedido nunca se revoca; la CRL se emite vacía | `nginx.conf:23`; `generar_pki.sh:95,114` | T07, T08: 200 con el cert de Pedro; `index.txt` con Pedro en estado `V` | `openssl ca -revoke` + CRL de Sub-CA y de Root + `ssl_crl` | T07, T08: 400 `certificate revoked` |
| ZT-04 | ALTA | Sin autorización: ningún `location` consulta la identidad; Soporte lee Finanzas (datos confidenciales) | `nginx.conf:25-33` | T06: 200 | `map` por OU + emisor + `verify`, 403 explícito (mínimo privilegio) | T06, T19: 403 |
| ZT-05 | CRÍTICA | Backends accesibles sin pasar por el gateway: escuchan en `0.0.0.0` sin autenticar | `backend_finanzas.py:20`, `backend_rrhh.py:20` | T15, T16: 200 a anónimo | Escucha en `127.0.0.1` + secreto compartido `X-Gateway-Token` (comparación en tiempo constante) | T15, T16: 403 |
| ZT-06 | ALTA | Suplantación de identidad: los backends se fían de `X-Client-DN` sin comprobar que lo puso el gateway | `backend_*.py` (`self.headers.get("X-Client-DN")`) | T17: 200 con DN forjado | El backend ignora toda petición sin token; el gateway pisa `X-Client-DN` | T17: 403; T18: el DN visto es el real |
| ZT-07 | MEDIA | El certificado del servidor lo emite la Sub-CA de empleados: mezcla de roles PKI (el certificado del servidor cuelga de la jerarquía de identidades de personas; no se probó su uso como cliente) | `generar_pki.sh:76` | `openssl x509 -issuer` sobre `server.crt` | Se emite desde la Root con `extendedKeyUsage=serverAuth`, `CA:FALSE` | `pki/server.crt` |
| ZT-08 | MEDIA | Certificados de cliente sin extensiones (`CA:FALSE`, `extendedKeyUsage=clientAuth`, `keyUsage`) | `generar_pki.sh:88-89,101-102` | `openssl x509 -text` | Sección `[v3_client]` en `openssl.cnf` | `pki/*.crt` |
| ZT-09 | MEDIA | Sin endurecimiento TLS: protocolos y suites por defecto, tickets de sesión, sin HSTS ni cabeceras de seguridad, versión de nginx visible | `nginx.conf:13-18` | cabeceras de respuesta | `ssl_protocols TLSv1.2 TLSv1.3`, suites AEAD, `ssl_session_tickets off`, HSTS, `nosniff`, `no-store`, `server_tokens off` | cabeceras |
| ZT-10 | MEDIA | Sin trazabilidad: `log_message` anulado en los backends, y `access_log` sin identidad del cliente | `backend_*.py:16-17`; `nginx.conf:10` | `rrhh.log` / `finanzas.log` vacíos | `log_format` con DN, serie, emisor, verificación y decisión; log de auditoría en backends | `nginx_access.log`, `*.log` |
| ZT-11 | BAJA | Superficie de ataque: cualquier ruta y método se reenvía; sin límite de peticiones | `nginx.conf:25-33` | — | `location / → 404`, solo GET/HEAD (405), `limit_req` | — |
| ZT-12 | INFO | Portabilidad: `arrancar_entorno.sh` usa `nginx -e`, que no existe en nginx 1.18 (Ubuntu 22.04); `generar_pki.sh` usa sustitución de procesos | `arrancar_entorno.sh:8`; `generar_pki.sh:78` | `nginx: invalid option: "e"` | Eliminado `-e`; `nginx -t` previo; extfile en disco | — |

## Resumen
- 15 de 19 pruebas de la matriz se comportaban de forma insegura en el entorno original (véase `pruebas_despues/resultado_verificacion.md`).
- Todas las pruebas esperadas como denegadas pasan a estar denegadas; el uso legítimo (Ana, Juan) se mantiene.
- Hallazgo de diseño importante (demostrado en `ejercicio_c/demo_defensa_emisor.txt`): la **Root CA es ancla de
  confianza**, por lo que la capa TLS por sí sola aceptaría un certificado de la Sub-CA de dispositivos en cuanto
  se publique su CRL. La separación de jerarquías necesita, además, el filtro por emisor en la política.
- Limitaciones residuales: ver sección c) del informe (CRL estática, roles en el certificado, postura del dispositivo).
