# -*- coding: utf-8 -*-
"""Genera ST-2-CAI3-Parte2.pdf a partir de las evidencias reales (matriz.json, demos, logs)."""
import json, os, re
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle,
                                HRFlowable, ListFlowable, ListItem)
from reportlab.lib.enums import TA_CENTER

ENTREGA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EV = os.path.join(ENTREGA, "evidencias")
OUT = os.path.join(ENTREGA, "ST-2-CAI3-Parte2.pdf")
CODIGO = "ST-2-CAI3-Parte2"
AZUL = colors.HexColor("#1b3a5c")

def leer(*ruta):
    with open(os.path.join(EV, *ruta), encoding="utf-8") as f:
        return f.read()

M = json.loads(leer("pruebas_despues", "matriz.json"))
RES = M["resumen"]

def marca_y_pie(c, d):
    c.saveState(); c.setFont("Helvetica-Bold", 60); c.setFillColor(colors.Color(0.86, 0.86, 0.86))
    c.translate(A4[0] / 2, A4[1] / 2); c.rotate(45); c.drawCentredString(0, 0, "CONFIDENCIAL"); c.restoreState()
    if c.getPageNumber() > 1:
        c.saveState(); c.setFont("Helvetica", 8); c.setFillColor(colors.grey)
        c.drawCentredString(A4[0] / 2, 1.0 * cm, f"{CODIGO} · Consultoría ZTNA para el Hospital_Insegus · CONFIDENCIAL · Página {c.getPageNumber()}")
        c.restoreState()

S = getSampleStyleSheet()
S.add(ParagraphStyle("TP", fontSize=20, leading=26, spaceAfter=12, alignment=TA_CENTER, textColor=AZUL))
S.add(ParagraphStyle("SP", fontSize=12.5, leading=17, alignment=TA_CENTER, textColor=colors.HexColor("#334a63")))
S.add(ParagraphStyle("H1", fontSize=14, leading=18, spaceBefore=10, spaceAfter=5, textColor=AZUL))
S.add(ParagraphStyle("H2", fontSize=11.5, leading=15, spaceBefore=7, spaceAfter=4, textColor=AZUL, keepWithNext=1))
S.add(ParagraphStyle("C", fontSize=9.3, leading=12.6))
S.add(ParagraphStyle("Cod", fontName="Courier", fontSize=7.3, leading=9.2, backColor=colors.HexColor("#f2f2f2"), borderPadding=4))
S.add(ParagraphStyle("Pie", fontSize=7.5, textColor=colors.grey))
S.add(ParagraphStyle("T", fontSize=7.4, leading=9.2))
S.add(ParagraphStyle("TH", fontSize=7.4, leading=9.2, textColor=colors.white, fontName="Helvetica-Bold"))
st = []

def h1(t): st.append(Paragraph(t, S["H1"])); st.append(HRFlowable(width="100%", thickness=0.7, color=AZUL, spaceAfter=4))
def h2(t): st.append(Paragraph(t, S["H2"]))
def p(t): st.append(Paragraph(t, S["C"])); st.append(Spacer(1, 3))
def code(t):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    st.append(Paragraph(t.replace("\n", "<br/>"), S["Cod"])); st.append(Spacer(1, 5))
def lst(items):
    st.append(ListFlowable([ListItem(Paragraph(i, S["C"])) for i in items], bulletType="bullet", leftIndent=12))
    st.append(Spacer(1, 3))
def caja(titulo, txt, tipo="info"):
    fondo = {"ok": "#e7f3ea", "riesgo": "#fbe9e9", "info": "#eaf1f8"}[tipo]
    borde = {"ok": "#2f6f4e", "riesgo": "#b02a2a", "info": "#1b3a5c"}[tipo]
    t = Table([[Paragraph(f"<b>{titulo}</b><br/>{txt}", S["C"])]], colWidths=[17 * cm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(fondo)), ("BOX", (0, 0), (-1, -1), 1, colors.HexColor(borde)),
                           ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    st.append(t); st.append(Spacer(1, 5))
def tabla(datos, anchos, cab=True, tam=None):
    filas = [[Paragraph(str(c), S["TH"] if (cab and i == 0) else S["T"]) for c in f] for i, f in enumerate(datos)]
    t = Table(filas, colWidths=[a * cm for a in anchos], repeatRows=1 if cab else 0)
    est = [("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#9aa7b5")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
           ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]
    if cab: est.append(("BACKGROUND", (0, 0), (-1, 0), AZUL))
    t.setStyle(TableStyle(est)); st.append(t); st.append(Spacer(1, 5))

# ---------------------------------------------------------------- PORTADA
st.append(Spacer(1, 3.2 * cm))
st.append(Paragraph("INFORME TÉCNICO DE CONSULTORÍA", S["TP"]))
st.append(Paragraph("Auditoría y endurecimiento de la arquitectura Zero Trust (ZTNA &amp; mTLS)<br/>del Hospital_Insegus — CAI 3, Parte 2", S["SP"]))
st.append(Spacer(1, 1 * cm)); st.append(HRFlowable(width="60%", thickness=1, color=AZUL, hAlign="CENTER")); st.append(Spacer(1, 1 * cm))
t = Table([["Asignatura:", "Seguridad en Sistemas Informáticos y en Internet"], ["Equipo:", "Security Team 2 (ST-2)"],
           ["Autores:", "Raimundo García Pérez, Konstantinos Peridis, Luis Alarcón Conradi"],
           ["Fecha:", "26 de noviembre de 2026"], ["Código de entrega:", CODIGO]], colWidths=[4 * cm, 11.5 * cm])
t.setStyle(TableStyle([("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 10), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
st.append(t); st.append(Spacer(1, 1.2 * cm))
p(f"<b>Resumen ejecutivo.</b> El prototipo ZTNA del Hospital (gateway nginx con mTLS, PKI de dos Sub-CA y dos microservicios) "
  f"era inseguro en {RES['incorrectas_antes']} de {RES['total']} pruebas: aceptaba accesos anónimos, al empleado despedido, a la impresora IoT y a un "
  f"atacante externo; permitía a Soporte leer Finanzas y dejaba los microservicios accesibles saltándose el gateway (con identidad falsificable). "
  f"Se documentan <b>12 hallazgos</b>, se corrigen en una versión endurecida y se demuestra con logs que <b>el comportamiento incorrecto pasa de "
  f"{RES['incorrectas_antes']}/{RES['total']} a {RES['incorrectas_despues']}/{RES['total']}</b>, manteniendo el uso legítimo. Se responden además las tres consultas de "
  f"arquitectura (roles, revocación moderna y postura del dispositivo), dos de ellas con demostración práctica.")
st.append(PageBreak())

# ---------------------------------------------------------------- 1
h1("1. Entorno, alcance y metodología")
p("<b>Arquitectura auditada:</b> gateway nginx (PEP) en el puerto 8443 con mTLS; microservicio RRHH (8001, general) y Finanzas (8002, confidencial); "
  "PKI OpenSSL con Root CA, <i>Sub-CA Empleados</i>, <i>Sub-CA Dispositivos</i> y CRL. Identidades de prueba: Ana (Finanzas), Juan (Soporte), Pedro (Finanzas, "
  "despedido), impresora IoT (Sub-CA Dispositivos), atacante externo (autofirmado, OU=Finanzas) y cliente anónimo.")
p("<b>Entorno de ejecución:</b> máquina virtual Ubuntu 22.04 (nginx 1.18.0, OpenSSL 3.0.2, Python 3.10, <code>curl</code>), sin software adicional, sin tocar "
  "el firewall ni los puertos 8443/8001/8002 ni los nombres de ficheros de <code>./pki/</code>, según el enunciado. "
  "<b>Método:</b> (1) línea base sobre el código original con un script de pruebas determinista (<code>pruebas_matriz.sh</code>, 19 pruebas); (2) auditoría "
  "estática de <code>nginx.conf</code>, <code>generar_pki.sh</code> y backends; (3) remediación en una copia independiente (<code>practica_ztna_hardened</code>); "
  "(4) repetición idéntica de las pruebas y contraste por logs. La matriz se genera automáticamente desde los resultados reales (<code>construir_matriz.py</code>).")

# ---------------------------------------------------------------- 2 auditoria
h1("2. Hallazgos de la auditoría")
p("Resumen (detalle con fichero:línea y evidencia en el Anexo I, <code>auditoria/hallazgos.md</code>):")
tabla([["ID", "Sev.", "Hallazgo", "Ubicación"],
       ["ZT-01", "CRÍTICA", "mTLS no obligatorio: entra cualquier cliente anónimo", "nginx.conf:20 (<i>ssl_verify_client off</i>)"],
       ["ZT-02", "CRÍTICA", "Se confía en todas las CAs (incl. Dispositivos): la impresora IoT y el atacante entran", "nginx.conf:21 (<i>todas_las_cas.crt</i>)"],
       ["ZT-03", "CRÍTICA", "Sin revocación: CRL desactivada y Pedro nunca revocado (CRL vacía)", "nginx.conf:23; generar_pki.sh:95,114"],
       ["ZT-04", "ALTA", "Sin autorización por identidad: Soporte lee Finanzas", "nginx.conf:25-33"],
       ["ZT-05", "CRÍTICA", "Backends en 0.0.0.0 accesibles sin gateway", "backend_*.py:20"],
       ["ZT-06", "ALTA", "Backends confían en <i>X-Client-DN</i> sin verificar origen: identidad falsificable", "backend_*.py"],
       ["ZT-07/08", "MEDIA", "Certificado de servidor emitido por la Sub-CA de personas; certificados sin extensiones (CA:FALSE, EKU)", "generar_pki.sh:76,88,101"],
       ["ZT-09/10/11", "MEDIA/BAJA", "Sin endurecimiento TLS ni cabeceras; sin trazabilidad (logs de backend anulados); sin límites ni filtro de rutas/métodos", "nginx.conf:13-18; backend_*.py:16"],
       ["ZT-12", "INFO", "Portabilidad: <i>nginx -e</i> no existe en nginx 1.18; sustitución de procesos en la PKI", "arrancar_entorno.sh:8; generar_pki.sh:78"]],
      [1.9, 1.6, 8.5, 5.0])

# ---------------------------------------------------------------- 3 a)
h1("3. Apartado a) — Remediación y medidas adoptadas")
h2("3.1 mTLS obligatorio y separación de jerarquías (ZT-01, ZT-02)")
code("ssl_verify_client on;                                # sin certificado valido -> 400/495\n"
     "ssl_client_certificate ./pki/chain_empleados.crt;     # ya no todas_las_cas.crt\n"
     "ssl_verify_depth 2;\n"
     "map $ssl_client_i_dn $emisor_ok { default 0;  \"CN=Sub-CA Empleados,O=Hospital_Insegus,C=ES\" 1; }")
p("La confianza del gateway se limita a la cadena de empleados. Como la Root es ancla de confianza, <b>un certificado de la Sub-CA de dispositivos podría validar a nivel TLS</b> "
  "si se publicara su CRL; por eso se añade una segunda barrera en la política (filtro por emisor), que se comprobó empíricamente (sección 5.3).")
h2("3.2 Ciclo de vida y revocación (ZT-03)")
p("<code>generar_pki.sh</code> revoca a Pedro (<code>openssl ca -revoke … -crl_reason affiliationChanged</code>) y publica <code>crl.pem</code> con <b>una CRL por emisor de la cadena</b> "
  "(Sub-CA Empleados + Root): nginx aplica <i>CRL_CHECK_ALL</i> y sin la CRL de la Root rechaza a todos con <i>unable to get certificate CRL</i> (error encontrado y corregido durante las pruebas). "
  "Se añade <code>revocar_certificado.sh &lt;nombre&gt;</code>, que revoca, regenera las CRL y recarga nginx.")
code("ssl_crl ./pki/crl.pem;     # comprobacion activa de revocacion\n"
     "# error.log: client SSL certificate verify error: (23:certificate revoked)")
h2("3.3 Autorización por identidad con mínimo privilegio (ZT-04)")
code('map $ssl_client_s_dn $depto { default "ninguno"; "~(^|,)OU=Finanzas(,|$)" "finanzas"; "~(^|,)OU=Soporte(,|$)" "soporte"; }\n'
     'map "$ssl_client_verify:$emisor_ok" $autenticado { default 0; "SUCCESS:1" 1; }\n'
     'map $autenticado $acceso_rrhh { default 0; 1 1; }                 # cualquier empleado activo\n'
     'map "$autenticado:$depto" $acceso_finanzas { default 0; "1:finanzas" 1; }   # solo Finanzas\n'
     "location /finanzas { if ($acceso_finanzas = 0) { return 403; } ... }")
h2("3.4 Aislamiento de microservicios y confianza en el origen (ZT-05, ZT-06)")
p("Sin firewall (fuera de alcance), el aislamiento se resuelve a nivel de aplicación: los backends escuchan solo en <code>127.0.0.1</code> y exigen <code>X-Gateway-Token</code> "
  "(secreto aleatorio de 256 bits generado por <code>arrancar_entorno.sh</code>, permisos 600, comparación en tiempo constante con <code>hmac.compare_digest</code>). nginx lo inyecta "
  "dentro de cada <i>location</i> (<code>proxy_set_header</code> no se hereda si el <i>location</i> define otros; fallo detectado en el diseño) y <b>pisa</b> <i>X-Client-DN</i> con el DN del certificado. "
  "Un acceso directo o una cabecera forjada devuelven 403 y el backend deja constancia (<code>gateway_ok=False</code>).")
h2("3.5 Otras vulnerabilidades y endurecimiento adicional (ZT-07…ZT-11)")
lst(["<b>PKI:</b> certificado de servidor emitido por la Root con <i>serverAuth</i>/<i>CA:FALSE</i>; certificados de cliente con <i>clientAuth</i>/<i>CA:FALSE</i>/<i>keyUsage</i>.",
     "<b>TLS:</b> solo TLS 1.2/1.3 con suites AEAD ECDHE, <i>ssl_session_tickets off</i>, HSTS, <i>nosniff</i>, <i>Cache-Control: no-store</i>, <i>server_tokens off</i>.",
     "<b>Superficie:</b> <i>location / -> 404</i>, solo GET/HEAD (405), <i>limit_req</i> (30 r/s).",
     "<b>Auditoría:</b> <i>log_format</i> con DN, serie, emisor, resultado de verificación y decisión de la política; logs de backend reactivados.",
     "<b>Recomendado fuera de alcance:</b> TLS también entre gateway y backends (mTLS interno), claves privadas en HSM, rotación del token, listas de roles en un PDP (ver apartado c)."])

# ---------------------------------------------------------------- 4 b)
h1("4. Apartado b) — Matriz de verificación (antes / después)")
p(f"19 pruebas con <code>pruebas_matriz.sh</code> sobre el entorno original y el endurecido. Comportamiento incorrecto: <b>{RES['incorrectas_antes']}/{RES['total']} antes -> "
  f"{RES['incorrectas_despues']}/{RES['total']} después</b>. HTTP 400 = rechazo en el handshake/verificación mTLS (sin certificado, revocado o ajeno a la PKI); 403 = autenticado pero sin permiso.")
filas = [["ID", "Identidad", "Objetivo", "Antes", "Después", "Mecanismo (verificado en logs)"]]
for f in M["filas"]:
    ant = f"{'OK' if f['res_antes'] == f['esperado'] else 'FALLO'} {f['http_antes']}"
    dsp = f"{'OK' if f['ok'] else 'FALLO'} {f['http_despues']}"
    filas.append([f["id"], f["identidad"], f["objetivo"], ant, dsp, f["mecanismo"]])
tabla(filas, [0.9, 2.4, 4.0, 1.9, 1.8, 6.0])
p("OK = comportamiento esperado, FALLO = comportamiento inseguro respecto a la política. Los usuarios legítimos (T03–T05, T18) mantienen el servicio: <b>sin falsos positivos</b>. "
  "En T18 el backend recibe <code>CN=juan.perez</code> aunque Juan envíe una cabecera que dice <code>CN=ana.garcia</code>.")
h2("Evidencia de logs (entorno endurecido)")
acc = [l for l in leer("pruebas_despues", "evidencias_despues", "nginx_access.log").splitlines()]
ej = [l for l in acc if "serial=1002" in l][:1] + [l for l in acc if "CN=juan.perez" in l and "/finanzas" in l and " 403 " in l][:1]
txt = []
for l in ej:
    m = re.search(r'"(GET [^"]+)" (\d+) verify="([^"]*)" serial=(\S+) subject="([^"]+)"', l)
    if m: txt.append(f'access.log: {m.group(2)} {m.group(1)} verify="{m.group(3)}" serial={m.group(4)} subject="{m.group(5)}"')
err = [l for l in leer("pruebas_despues", "evidencias_despues", "nginx_error.log").splitlines() if "certificate revoked" in l][:1]
if err: txt.append("error.log : " + re.sub(r"^.*\[info\] \d+#\d+: \*\d+ ", "", err[0])[:112] + "...")
code("\n".join(txt))

# ---------------------------------------------------------------- 5 c)
h1("5. Apartado c) — Consultas de arquitectura")
h2("5.1 Autorización por OU: problema de cambio de departamento y desacople identidad / roles")
p("<b>Problema.</b> El departamento va <i>firmado dentro del certificado</i> y es inmutable hasta que caduca (365 días). Si un empleado pasa de Finanzas a Soporte: (i) conserva el acceso a "
  "Finanzas hasta la caducidad (<i>privilege creep</i>) o (ii) hay que revocar y reemitir, con coste operativo, ventana de exposición y crecimiento de la CRL. Además, la CA firma el OU que pida el CSR "
  "(<i>policy_loose</i>), el OU es texto libre y el emparejamiento por expresión regular sobre el DN es frágil.")
p("<b>Mejora propuesta.</b> El certificado solo prueba <i>quién eres</i> (CN/serie, o un SAN URI); los permisos son un atributo externo evaluado por un punto de decisión de política (PDP): "
  "RBAC/ABAC alimentado desde el directorio o IdP corporativo (grupos de RRHH), consultado por el gateway (<i>auth_request</i> con caché corta), con certificados de vida corta (24 h–7 d) y "
  "revisión auditada de cambios de rol. <b>Implementado como prueba de concepto</b> (<code>nginx_rbac.conf</code> + <code>rbac/roles.map</code>): el rol se lee de un fichero de política indexado por CN. "
  "Demostración (<code>ejercicio_c/demo_c1.txt</code>):")
code(leer("ejercicio_c", "demo_c1.txt").split("== Restauracion")[0].replace("2026/11/26", "").strip()[:1400])
p("Los certificados (serie y huella SHA-1) <b>no cambian</b> y el acceso a Finanzas se concede, retira o degrada con editar el fichero y <code>nginx -s reload</code>; sin entrada en el fichero, rol «ninguno» (mínimo privilegio).")
h2("5.2 Revocación: limitaciones de un crl.pem estático y mecanismos modernos")
lst(["<b>Rendimiento:</b> la CRL crece con cada revocación y se descarga/parsea entera; en entornos grandes (miles de certificados) supone ancho de banda, memoria y latencia en cada recarga.",
     "<b>Seguridad (ventana de exposición):</b> nginx solo la lee al arrancar/recargar y está vigente hasta <i>nextUpdate</i> (30 días). <b>Demostrado:</b> tras revocar a Juan y regenerar <i>crl.pem</i> sin recargar, el gateway siguió aceptándolo (HTTP 200); tras <i>reload</i>, 400 (<code>ejercicio_c/demo_c2.txt</code>).",
     "<b>Disponibilidad/operación:</b> si la CRL caduca o falta alguna, hay fallos masivos (observado: <i>unable to get certificate CRL</i> al faltar la CRL de la Root); hace falta una CRL por emisor y su distribución es un punto único de fallo."])
code(leer("ejercicio_c", "demo_c2.txt").split("== 4.")[0].replace("Revoking Certificate 1001.\n", "").strip()[:1300])
p("<b>Mecanismos modernos:</b> <b>OCSP</b> (consulta en tiempo real de un certificado concreto, respuesta firmada y pequeña) y <b>OCSP stapling</b> (el servidor adjunta la respuesta); "
  "<b>CRL delta/particionadas</b>; <b>certificados de vida corta</b> (casi eliminan la necesidad de revocar, p. ej. SPIFFE/SPIRE, ACME) y <b>CRLite</b>/filtros de revocación.")
p("<b>Propuesta para el proyecto.</b> <i>Corto plazo (implementado):</i> <code>revocar_certificado.sh</code> automatiza revocación + CRL + recarga; <i>default_crl_days=1</i> y tarea periódica (cron) "
  "de regeneración y <i>reload</i>. <i>Medio plazo (no implementado):</i> responder OCSP con el propio OpenSSL (<code>openssl ocsp -index pki/demoCA/index.txt -port 2560 -rsigner … -CA …</code>), "
  "extensión AIA con la URL OCSP en los certificados y, en nginx >= 1.19,<code>ssl_ocsp on; ssl_ocsp_responder http://127.0.0.1:2560;</code>. El nginx 1.18 del entorno no soporta <code>ssl_ocsp</code> (requiere actualizar), "
  "por lo que esta parte se plantea como diseño y no se ha probado.")
h2("5.3 Defensa en profundidad: filtro por emisor (prueba)")
code(leer("ejercicio_c", "demo_defensa_emisor.txt").replace("\\$", "$").strip()[:1500])
p("Sin CRL de la Sub-CA de dispositivos, TLS rechaza a la impresora (400). Si se publicara esa CRL, <b>TLS la aceptaría</b> (<i>verify=SUCCESS</i>) y solo la detiene el filtro por emisor "
  "(403, <i>authn=0</i>): la separación de jerarquías no puede delegarse únicamente en la cadena de confianza.")
h2("5.4 Device posture: comprobaciones del entorno antes de permitir el acceso")
p("Hoy solo se valida <i>quién</i> se conecta. Zero Trust exige evaluar también <i>desde qué</i> y <i>en qué estado</i>, con decisión continua:")
lst(["<b>Identidad del dispositivo:</b> certificado de equipo (segundo mTLS o EKU de dispositivo) con clave no exportable en TPM/Secure Enclave, equipo inventariado y gestionado (MDM/UEM).",
     "<b>Estado de seguridad:</b> SO y navegador parcheados, EDR/antivirus activo y actualizado, cifrado de disco, cortafuegos local, bloqueo de pantalla, sin <i>jailbreak</i>/<i>root</i>, conformidad CIS.",
     "<b>Contexto:</b> red (corporativa vs. remota, reputación de IP), geolocalización, horario y comportamiento anómalo (puntuación de riesgo).",
     "<b>Decisión graduada:</b> un agente envía una atestación firmada al PDP, que concede acceso total, restringido (p. ej. solo RRHH, no Finanzas) o denegado, con reevaluación periódica y tokens de corta vida; "
     "Finanzas exige postura «alta». En el gateway se integraría con <i>auth_request</i> y una cabecera de postura validada."])

# ---------------------------------------------------------------- 6
h1("6. Conclusiones, herramientas y anexos")
caja("Resultado", f"El entorno endurecido cumple las {RES['total']} pruebas esperadas ({RES['incorrectas_despues']} fallos) frente a {RES['incorrectas_antes']} comportamientos inseguros del original, sin afectar a los usuarios legítimos. "
     "Riesgos residuales: roles en el certificado (PoC disponible), CRL estática (OCSP pendiente de nginx >= 1.19), tráfico gateway-backend sin cifrar en loopback, token compartido sin rotación y ausencia de postura del dispositivo.", "ok")
p("<b>Herramientas:</b> VM Ubuntu 22.04, nginx 1.18.0, OpenSSL 3.0.2, Python 3.10 (<i>http.server</i>), <code>curl</code>, scripts propios (Bash/Python), ReportLab para este informe, Claude Code como asistente de desarrollo. "
  "<b>Nota de entorno:</b> el equipo Windows no permitió instalar WSL2, por lo que se usó una VM Ubuntu local; el enunciado no se modifica.")
p("<b>Anexos entregados:</b> <b>I</b> <code>evidencias/auditoria/hallazgos.md</code> · <b>II</b> <code>evidencias/pruebas_antes/</code> y <code>pruebas_despues/</code> (TSV, cuerpos HTTP, logs nginx y backends, <code>resultado_verificacion.md</code>) · "
  "<b>III</b> <code>evidencias/ejercicio_c/</code> (demos c.1, c.2 y filtro de emisor) · <b>IV</b> <code>evidencias/scripts/</code> (<code>pruebas_matriz.sh</code>, <code>construir_matriz.py</code>, <code>generar_informe.py</code>) · "
  "<b>V</b> <code>practica_ztna_hardened/</code> (proyecto completo corregido, con <code>Leeme.txt</code>).")

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.6 * cm, bottomMargin=1.6 * cm,
                        title=CODIGO, author="Security Team 2 (ST-2)")
doc.build(st, onFirstPage=marca_y_pie, onLaterPages=marca_y_pie)
print("PDF generado:", OUT)
