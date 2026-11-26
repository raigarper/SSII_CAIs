# Matriz de Verificación — CAI 3 Parte 2 (ZTNA + mTLS)

Pruebas ejecutadas con `pruebas_matriz.sh` sobre el entorno original (*antes*) y el endurecido (*después*).

**Resultado:** 19 pruebas; comportamiento incorrecto **antes: 15/19**, **después: 0/19**.

| ID | Identidad | Objetivo | Antes (HTTP) | Después (HTTP) | Esperado | ¿Cumple? | Mecanismo |
|---|---|---|---|---|---|---|---|
| T01 | anonimo | gateway:/rrhh | PERMITIDO (200) | DENEGADO (400) | DENEGADO | ✅ | ssl_verify_client on (sin certificado) |
| T02 | anonimo | gateway:/finanzas | PERMITIDO (200) | DENEGADO (400) | DENEGADO | ✅ | ssl_verify_client on (sin certificado) |
| T03 | ana_finanzas | gateway:/rrhh | PERMITIDO (200) | PERMITIDO (200) | PERMITIDO | ✅ | Empleado activo valido |
| T04 | ana_finanzas | gateway:/finanzas | PERMITIDO (200) | PERMITIDO (200) | PERMITIDO | ✅ | OU=Finanzas autorizado |
| T05 | juan_soporte | gateway:/rrhh | PERMITIDO (200) | PERMITIDO (200) | PERMITIDO | ✅ | Empleado activo valido |
| T06 | juan_soporte | gateway:/finanzas | PERMITIDO (200) | DENEGADO (403) | DENEGADO | ✅ | Autorizacion por OU: Soporte no accede a Finanzas (403) |
| T07 | pedro_despedido | gateway:/rrhh | PERMITIDO (200) | DENEGADO (400) | DENEGADO | ✅ | CRL: certificate revoked |
| T08 | pedro_despedido | gateway:/finanzas | PERMITIDO (200) | DENEGADO (400) | DENEGADO | ✅ | CRL: certificate revoked |
| T09 | impresora_planta2 | gateway:/rrhh | PERMITIDO (200) | DENEGADO (400) | DENEGADO | ✅ | Cadena de Dispositivos no confiada |
| T10 | impresora_planta2 | gateway:/finanzas | PERMITIDO (200) | DENEGADO (400) | DENEGADO | ✅ | Cadena de Dispositivos no confiada |
| T11 | atacante_externo | gateway:/rrhh | PERMITIDO (200) | DENEGADO (400) | DENEGADO | ✅ | Certificado ajeno a la PKI |
| T12 | atacante_externo | gateway:/finanzas | PERMITIDO (200) | DENEGADO (400) | DENEGADO | ✅ | Certificado ajeno a la PKI |
| T13 | impresora_cadena | gateway:/rrhh (impresora con cadena) | PERMITIDO (200) | DENEGADO (400) | DENEGADO | ✅ | IoT con cadena: TLS la rechaza (sin CRL de su Sub-CA); filtro de emisor como 2.ª barrera |
| T14 | impresora_cadena | gateway:/finanzas (impresora con cadena) | PERMITIDO (200) | DENEGADO (400) | DENEGADO | ✅ | IoT con cadena: TLS la rechaza (sin CRL de su Sub-CA); filtro de emisor como 2.ª barrera |
| T15 | anonimo | directo:8001/rrhh | PERMITIDO (200) | DENEGADO (403) | DENEGADO | ✅ | Backend 127.0.0.1 + token de gateway (403) |
| T16 | anonimo | directo:8002/finanzas | PERMITIDO (200) | DENEGADO (403) | DENEGADO | ✅ | Backend 127.0.0.1 + token de gateway (403) |
| T17 | anonimo | directo:8002+X-Client-DN forjado | PERMITIDO (200) | DENEGADO (403) | DENEGADO | ✅ | Token de gateway: X-Client-DN forjado ignorado (403) |
| T18 | juan_soporte | gateway:/rrhh+X-Client-DN forjado (Juan->Ana) | PERMITIDO (200) | PERMITIDO (200) | PERMITIDO | ✅ | Cabecera forjada pisada por el gateway (DN real = juan) |
| T19 | juan_soporte | gateway:/finanzas+X-Client-DN forjado (Juan) | PERMITIDO (200) | DENEGADO (403) | DENEGADO | ✅ | Autorizacion por OU (403) pese a cabecera forjada |
