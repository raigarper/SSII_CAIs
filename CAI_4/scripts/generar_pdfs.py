"""Genera informe_CAI4_Nmap.pdf a partir de las evidencias y figuras."""
import os
from PIL import Image as PILImage
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Preformatted, Table, TableStyle,
                                PageBreak, Image, KeepTogether)

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV, FIG = os.path.join(BASE, "evidencias"), os.path.join(BASE, "figuras")

def ev(name, first=None, last=None, maxw=100):
    with open(os.path.join(EV, name), encoding="utf-8", errors="replace") as f:
        lines = [l.rstrip("\n") for l in f if not l.startswith("# Nmap")]
    lines = [l for l in lines if l.strip()]
    if first is not None: lines = lines[first:last]
    return "\n".join(l[:maxw] for l in lines)

ss = getSampleStyleSheet(); NAVY = colors.HexColor("#1f3a5f")
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=15, spaceBefore=12, spaceAfter=6, textColor=NAVY)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=11.5, spaceBefore=8, spaceAfter=4, textColor=NAVY)
P = ParagraphStyle("P", parent=ss["BodyText"], fontSize=10, leading=14.2, spaceAfter=6)
CODE = ParagraphStyle("CODE", fontName="Courier", fontSize=7.6, leading=9.4, backColor=colors.HexColor("#f2f4f7"),
                      borderPadding=4, spaceAfter=8)
CAP = ParagraphStyle("CAP", parent=P, fontSize=8.5, leading=11, textColor=colors.HexColor("#555555"), spaceAfter=10)
CELL = ParagraphStyle("c", parent=P, fontSize=8.8, leading=11, spaceAfter=0)

def code(t): return Preformatted(t, CODE)
def c(t): return Paragraph(t, CELL)
def fig(name, width_cm, caption):
    w, h = PILImage.open(os.path.join(FIG, name)).size
    return KeepTogether([Image(os.path.join(FIG, name), width=width_cm*cm, height=width_cm*cm*h/w),
                         Paragraph(caption, CAP)])
def tbl(data, widths):
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                           ("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f4f7")])]))
    return t
def hdr(*cols): return [Paragraph("<font color='white'><b>%s</b></font>" % x, CELL) for x in cols]

def footer(cv, d):
    cv.saveState(); cv.setFont("Helvetica", 8); cv.setFillColor(colors.grey)
    cv.drawString(2*cm, 1.2*cm, "SSII · CAI 4 · Nmap · Security Team 2"); cv.drawRightString(A4[0]-2*cm, 1.2*cm, "Página %d" % d.page)
    cv.restoreState()

s = []
# ---- Portada
s += [Spacer(1, 3*cm), Paragraph("CAI 4. Trabajo de seguridad", ParagraphStyle("t0", parent=H1, fontSize=13)),
      Paragraph("Nmap: reconocimiento de redes y servicios, y su detección defensiva",
                ParagraphStyle("t1", parent=H1, fontSize=22, leading=27, spaceAfter=18)),
      Paragraph("Seguridad en Sistemas Informáticos y en Internet · Security Team 2", P),
      Paragraph("Fecha: 26/11/2026. Nmap 7.80 (Windows) con Npcap 0.9982.", P), Spacer(1, 1*cm),
      Paragraph("<b>Resumen.</b> Se estudia Nmap como herramienta de reconocimiento, la fase previa de cualquier ataque o auditoría. "
                "Primero se explican desde cero los conceptos de red necesarios (direcciones IP, puertos, TCP y servicios). "
                "Después se describen los tipos de escaneo y se ejecutan en un laboratorio controlado: un objetivo propio en 127.0.0.1 "
                "con servicios simulados y scanme.nmap.org, un servidor que el proyecto Nmap ofrece para pruebas. Por último se analiza "
                "la huella que deja un escaneo en la red y cómo detectarlo y mitigarlo. Todas las salidas citadas están en la carpeta "
                "<i>evidencias</i> y son reproducibles con los comandos del informe.", P),
      Spacer(1, 0.6*cm),
      Paragraph("<b>Índice.</b> 1 Introducción · 2 Conceptos previos desde cero · 3 Qué es y cómo funciona Nmap · 4 Laboratorio · "
                "5 Práctica · 6 Visión defensiva · 7 Limitaciones y ética · 8 Conclusiones · 9 Glosario · 10 Referencias", P),
      PageBreak()]

# ---- 1 Introduccion
s += [Paragraph("1. Introducción y objetivos", H1),
      Paragraph("Antes de entrar a un edificio, un ladrón estudia qué puertas y ventanas tiene, cuáles están abiertas y qué cerraduras usan. "
                "Con los sistemas informáticos ocurre lo mismo: antes de atacar (o de proteger) un equipo hay que saber <b>qué ofrece a la red</b>. "
                "Nmap (<i>Network Mapper</i>) es la herramienta libre más usada para obtener esa información. Envía paquetes preparados "
                "a un objetivo y deduce, a partir de las respuestas, qué equipos están activos, qué puertos tienen abiertos, qué programa y "
                "versión atiende cada uno y, con cierta fiabilidad, qué sistema operativo usan.", P),
      Paragraph("El trabajo persigue tres objetivos: (1) entender cómo funcionan los escaneos principales a nivel de paquetes; "
                "(2) demostrarlos de forma práctica y legal; (3) identificar su huella y proponer contramedidas (visión Blue Team). "
                "Enlaza con las CAI anteriores, en las que se trabajó con auditoría Red/Blue Team: aquí nos centramos en la fase de reconocimiento.", P),
      fig("f_ciclo.png", 15.5, "Figura 1. El reconocimiento es la primera fase del ciclo de un ataque; Nmap actúa ahí."),
      Paragraph("<b>Aviso legal.</b> Escanear sistemas ajenos sin autorización puede constituir delito y vulnerar las normas de uso de las redes. "
                "En este trabajo solo se escanea el propio equipo (127.0.0.1) y scanme.nmap.org, servidor que el proyecto Nmap pone a disposición para pruebas.", P)]

# ---- 2 Conceptos previos
s += [Paragraph("2. Conceptos previos desde cero", H1),
      Paragraph("Esta sección explica, sin suponer conocimientos previos, lo mínimo necesario para entender qué hace Nmap.", P),
      Paragraph("2.1 Direcciones IP y puertos", H2),
      Paragraph("Cada equipo conectado a una red tiene una <b>dirección IP</b> (por ejemplo 45.33.32.156), que funciona como la dirección postal "
                "del edificio. Un mismo equipo ofrece varios servicios a la vez (web, correo, acceso remoto…), y para no mezclarlos usa los "
                "<b>puertos</b>: números entre 0 y 65535 que actúan como los números de puerta o de buzón dentro del edificio. Por convención "
                "el puerto 80 es la web (HTTP), el 22 el acceso remoto seguro (SSH) y el 21 la transferencia de archivos (FTP). "
                "La dirección 127.0.0.1 (<i>localhost</i>) es el propio equipo y no sale a la red.", P),
      Paragraph("2.2 Servicios, banners y versiones", H2),
      Paragraph("Un puerto está <b>abierto</b> cuando hay un programa (servicio) escuchando en él. Al conectarse, muchos servicios se presentan "
                "con un texto llamado <b>banner</b> que suele incluir el nombre del programa y su versión, por ejemplo "
                "<i>220 ProFTPD 1.3.3c Server</i>. Conocer la versión es valioso: si una versión tiene vulnerabilidades públicas (CVE), un atacante sabe "
                "qué exploit probar y un defensor sabe qué debe actualizar.", P),
      Paragraph("2.3 TCP y el saludo en tres pasos", H2),
      Paragraph("La mayoría de servicios usan TCP, un protocolo que antes de enviar datos establece una conexión mediante tres mensajes "
                "(<i>three-way handshake</i>): el cliente envía <b>SYN</b> («quiero conectar»), el servidor responde <b>SYN/ACK</b> («de acuerdo») "
                "y el cliente confirma con <b>ACK</b>. Si el puerto está cerrado, el servidor responde <b>RST</b> («no hay nadie»). "
                "Si hay un firewall que descarta el paquete, no llega respuesta alguna. Nmap aprovecha precisamente que cada caso se distingue "
                "por la respuesta (Figura 2). UDP, en cambio, no tiene conexión: se envía el datagrama y solo contesta quien tenga algo que decir, "
                "por eso escanearlo es mucho más lento y ambiguo.", P),
      fig("f_handshake.png", 16.5, "Figura 2. Intercambio de paquetes: TCP connect (-sT) completa la conexión; el escaneo SYN (-sS) la deja a medias; "
                                   "un puerto cerrado responde con RST."),
      Paragraph("2.4 Firewall", H2),
      Paragraph("Un <b>firewall</b> es un filtro que decide qué paquetes entran o salen según reglas (origen, destino, puerto, protocolo). "
                "Puede descartar en silencio (el escáner no recibe nada) o rechazar (devuelve RST o un error ICMP). Esa diferencia deja pistas "
                "que Nmap interpreta como estado <i>filtered</i>.", P)]

# ---- 3 Nmap
s += [Paragraph("3. Qué es y cómo funciona Nmap", H1),
      Paragraph("Un escaneo de Nmap se organiza en fases que se activan con opciones de la línea de órdenes (Figura 3). Primero descubre si el equipo "
                "está activo, luego prueba puertos, después identifica el servicio y la versión, opcionalmente el sistema operativo y, "
                "por último, puede ejecutar scripts.", P),
      fig("f_fases.png", 15.5, "Figura 3. Fases de un escaneo y opción de Nmap asociada a cada una."),
      Paragraph("3.1 Estados de un puerto", H2),
      fig("f_estados.png", 14.5, "Figura 4. Nmap deduce el estado de un puerto por la respuesta a su sonda SYN."),
      tbl([hdr("Estado", "Significado", "Respuesta típica (TCP)"),
           [c("open"), c("Hay un servicio escuchando"), c("SYN/ACK")],
           [c("closed"), c("Accesible pero sin servicio"), c("RST")],
           [c("filtered"), c("Un firewall descarta o bloquea las sondas"), c("Sin respuesta o ICMP unreachable")],
           [c("open|filtered"), c("No se puede distinguir (UDP, FIN, NULL, Xmas)"), c("Sin respuesta")]], [3*cm, 7.5*cm, 6.5*cm]),
      Spacer(1, 6), Paragraph("3.2 Tipos de escaneo principales", H2),
      tbl([hdr("Opción", "Técnica", "Características"),
           [c("-sn"), c("Descubrimiento de hosts (ping scan)"), c("No escanea puertos; usa ARP en red local e ICMP/TCP fuera de ella")],
           [c("-sT"), c("TCP connect"), c("Completa el handshake con la llamada connect() del sistema operativo; no requiere privilegios; muy visible en los logs de la aplicación")],
           [c("-sS"), c("SYN (half-open)"), c("Envía SYN y, si llega SYN/ACK, responde RST sin completar la conexión; requiere privilegios; es el modo por defecto")],
           [c("-sU"), c("UDP"), c("Lento (los puertos cerrados limitan los ICMP de respuesta); muchos resultados open|filtered")],
           [c("-sV"), c("Detección de versión"), c("Lee banners y envía sondas específicas para identificar servicio y versión")],
           [c("-O"), c("Detección de SO"), c("Analiza la pila TCP/IP (TTL, ventana, opciones) frente a una base de huellas")],
           [c("--script"), c("Nmap Scripting Engine (NSE)"), c("Scripts en Lua: banners, cabeceras, FTP anónimo, vulnerabilidades conocidas…")]],
          [2.4*cm, 4.6*cm, 10*cm]),
      Spacer(1, 6), Paragraph("3.3 Plantillas de temporización", H2),
      Paragraph("Las plantillas -T0 a -T5 (<i>paranoid, sneaky, polite, normal, aggressive, insane</i>) regulan el paralelismo, los tiempos de espera y "
                "los retardos entre sondas. Las lentas (-T0, -T1) intentan evadir detectores basados en umbrales a costa de tardar horas; "
                "las rápidas (-T4, -T5) son útiles en redes fiables, pero generan mucho ruido y pueden dar falsos negativos si la red pierde paquetes.", P)]

# ---- 4 Laboratorio
s += [Paragraph("4. Laboratorio", H1),
      Paragraph("Para obtener resultados reproducibles sin tocar redes ajenas se montó el laboratorio de la Figura 5.", P),
      fig("f_lab.png", 14.5, "Figura 5. Laboratorio: objetivo local con servicios simulados y servidor de pruebas autorizado."),
      Paragraph("<b>Objetivo local.</b> El script <i>scripts/objetivo_lab.py</i> levanta en 127.0.0.1 tres servicios simulados que imitan software antiguo: "
                "un FTP con banner «ProFTPD 1.3.3c» (puerto 2121), un SSH con banner «OpenSSH_5.3» (2222) y un HTTP con cabecera «Apache/2.2.8» (8080). "
                "Son simples servidores Python: <b>no son vulnerables ni reales</b>, solo presentan banners para mostrar la detección de versiones. "
                "Se eligieron puertos altos para no necesitar privilegios de administrador.", P),
      Paragraph("<b>Objetivo remoto.</b> scanme.nmap.org (45.33.32.156), autorizado por el proyecto Nmap para pruebas, con escaneos rápidos y sin carga agresiva.", P),
      Paragraph("<b>Herramientas.</b> Nmap 7.80 en Windows 10, Npcap 0.9982, Wireshark/tshark y Python 3.10. Todas las salidas se guardaron con -oN/-oX en la carpeta evidencias.", P)]

# ---- 5 Practica
s += [Paragraph("5. Práctica: escaneos y resultados", H1),
      Paragraph("5.1 Escaneo TCP connect", H2),
      code("nmap -sT -p 2121,2222,8080,9999 127.0.0.1\n\n" + ev("01_connect.txt", 1, None)),
      Paragraph("Fichero: evidencias/01_connect.txt. Los tres puertos con servicio aparecen abiertos. El nombre de servicio (ccproxy-ftp, EtherNetIP-1, "
                "http-proxy) lo deduce Nmap solo del número de puerto mediante su fichero nmap-services, por lo que es incorrecto: todavía no se ha "
                "comprobado nada. El puerto 9999 sale <i>filtered</i> porque en Windows las conexiones a puertos cerrados de loopback no devuelven un reset "
                "inmediato y Nmap agota el tiempo; en el escaneo SYN siguiente ese mismo puerto aparece correctamente como <i>closed</i>. "
                "Es un ejemplo de que el estado reportado depende de la técnica y de la pila del sistema.", P),
      Paragraph("5.2 Escaneo SYN con detección de versiones", H2),
      code("nmap -sS -sV -p 1-10000 --version-light 127.0.0.1\n\n" + ev("02_syn_version.txt", 1, 17, 96)),
      fig("t_version.png", 13.5, "Figura 6. Salida real del escaneo con detección de versiones (evidencias/02_syn_version.txt)."),
      Paragraph("Ahora sí se identifican los servicios por su banner: ftp ProFTPD 1.3.3c, ssh y Apache httpd 2.2.8. Nmap <b>confía en lo que declara el servicio</b>: "
                "nuestros servidores son falsos y aun así se reportan con esas versiones, lo que demuestra que un banner modificado puede engañar al atacante "
                "(y a un auditor). El escaneo revela además servicios reales del propio equipo (RPC 135, SMB 445…), lo que ilustra su valor para inventariar "
                "la superficie expuesta de una máquina.", P),
      Paragraph("5.3 Objetivo remoto: scanme.nmap.org", H2),
      code("nmap -sS -sV -T4 -F scanme.nmap.org\n\n" + ev("03_scanme.txt", 1, 7, 100)),
      fig("t_scanme.png", 13.5, "Figura 7. Escaneo rápido (-F, 100 puertos más comunes) de scanme.nmap.org (evidencias/03_scanme.txt)."),
      Paragraph("Se detectan 22/ssh (OpenSSH 6.6.1p1 Ubuntu), 53/dns y 80/http (Apache 2.4.7) y el sistema operativo Linux. Son versiones antiguas, algo esperable en un "
                "servidor de demostración; en un entorno real, esta información sería la base para buscar CVE aplicables. El escaneo completo tardó 25 s.", P),
      Paragraph("5.4 Scripts NSE", H2),
      code("nmap -sV -p 2121,2222,8080 --script banner,http-headers,http-title,ftp-anon 127.0.0.1\n\n" + ev("04_nse.txt", 1, 17, 96)),
      Paragraph("Fichero: evidencias/04_nse.txt. NSE extrae banners completos, cabeceras HTTP y el título de la web («Directory listing for /»), información útil para "
                "un atacante y que en la práctica suele estar de más. No se ejecutó --script vuln contra el laboratorio, ya que los servicios son simulados y no tendría "
                "significado; frente a servicios reales identificaría CVE conocidos asociados a la versión detectada. El script ftp-anon comprueba si el FTP admite "
                "acceso anónimo, un fallo de configuración frecuente.", P),
      Paragraph("5.5 Qué ocurre en los paquetes: SYN frente a connect", H2),
      code("nmap -sS -p 2121,9999 --packet-trace --reason 127.0.0.1\n\n" + ev("05_packet_trace_syn.txt", 1, 9, 102)),
      fig("t_trace.png", 13.5, "Figura 8. Traza de paquetes de un escaneo SYN (evidencias/05_packet_trace_syn.txt)."),
      Paragraph("Secuencia en un puerto abierto: SYN (con win=1024 y MSS 1460, valores característicos de Nmap) -> SYN/ACK del objetivo -> RST de Nmap. La conexión "
                "nunca llega a establecerse. En el puerto cerrado la respuesta es RST/ACK. En cambio, el modo connect (evidencias/06_packet_trace_connect.txt) usa la pila "
                "del sistema operativo y completa la conexión, por lo que el servicio llega a registrarla.", P),
      Paragraph("5.6 Efecto de la temporización", H2),
      fig("f_timing.png", 9.5, "Figura 9. Tiempo para escanear 100 puertos en loopback (evidencias/07_timing_resumen.txt)."),
      Paragraph("En loopback no hay latencia ni pérdida de paquetes, por lo que -T3 y -T5 no se distinguen; en una red real -T5 podría perder resultados. -T2 es unas 60 veces más "
                "lento. Se descartó una prueba con -T0 porque introduce esperas de minutos por sonda y habría bloqueado la sesión de trabajo.", P)]

# ---- 6 Defensa
s += [Paragraph("6. Visión defensiva (Blue Team)", H1),
      Paragraph("6.1 Huella de un escaneo", H2),
      Paragraph("A partir de las trazas anteriores, un escaneo SYN se reconoce por: (a) muchos SYN desde una misma IP origen hacia muchos puertos destino distintos en poco tiempo; "
                "(b) conexiones que no pasan del SYN/ACK y se cierran con RST sin intercambio de datos; (c) valores fijos en las cabeceras (ventana 1024, opciones TCP "
                "concretas, mismo número de secuencia reutilizado entre sondas), que además son una firma de Nmap en su modo por defecto; (d) en connect y -sV, conexiones cortas "
                "con banners leídos y cerrados que quedan en los registros de los servicios.", P),
      Paragraph("<b>Limitación.</b> No se logró una captura .pcapng en el adaptador loopback con tshark en este equipo; la evidencia de paquetes proviene de --packet-trace de Nmap, "
                "que muestra los mismos paquetes enviados y recibidos.", P),
      fig("f_defensa.png", 15.5, "Figura 10. Capas de defensa frente al reconocimiento."),
      Paragraph("6.2 Detección", H2),
      Paragraph("<b>IDS/IPS.</b> Suricata o Snort permiten reglas por umbral. Ejemplo conceptual (no probado en el laboratorio):", P),
      code('alert tcp any any -> $HOME_NET any (msg:"Posible escaneo SYN"; flags:S;\n'
           '  threshold:type both, track by_src, count 20, seconds 5; sid:1000001; rev:1;)'),
      Paragraph("<b>Firewall y registros.</b> Registrar conexiones denegadas y alertar al superar un número de puertos distintos por origen. "
                "<b>Wireshark/tshark.</b> Un filtro de visualización útil es tcp.flags.syn==1 &amp;&amp; tcp.flags.ack==0.", P),
      Paragraph("6.3 Mitigación", H2),
      tbl([hdr("Medida", "Efecto"),
           [c("Firewall con política de denegación por defecto"), c("Solo los puertos necesarios son visibles; el resto aparece como filtered")],
           [c("Limitar la tasa de conexiones nuevas por origen"), c("Ralentiza los escaneos rápidos (-T4/-T5)")],
           [c("Bloqueo dinámico (fail2ban, portsentry)"), c("Banea la IP tras detectar el patrón")],
           [c("Reducir banners y cabeceras de versión"), c("Menos información útil para -sV y NSE (no sustituye al parcheo)")],
           [c("Segmentación y acceso por VPN/ZTNA"), c("El escaneo externo no alcanza los servicios internos")],
           [c("Parchear y desactivar servicios innecesarios"), c("Reduce lo que Nmap puede encontrar")]], [7.5*cm, 9.5*cm]),
      Spacer(1, 6),
      Paragraph("Ninguna medida impide por completo el escaneo: el objetivo es reducir la información obtenida y detectarlo pronto. Ocultar banners es defensa en profundidad, "
                "no seguridad por sí misma (<i>security through obscurity</i>).", P)]

# ---- 7 Limitaciones
s += [Paragraph("7. Limitaciones y ética", H1),
      Paragraph("<b>Laboratorio simplificado.</b> Los servicios son simulados y el escaneo local no tiene latencia ni firewall intermedio, por lo que los tiempos y las pérdidas "
                "de paquetes no representan una red real. Los resultados sobre scanme.nmap.org dependen del estado de ese servidor en el momento de la prueba. "
                "<b>Detección de SO y vulnerabilidades.</b> No se ejecutó -O ni --script vuln; se describen teóricamente. "
                "<b>Ética y legalidad.</b> Nmap es una herramienta de doble uso. Se debe escanear solo con autorización escrita del propietario; las auditorías reales "
                "definen alcance, horarios e intensidad. Escanear de forma masiva o ajena puede considerarse acceso no autorizado.", P),
      Paragraph("8. Conclusiones", H1),
      Paragraph("Nmap es sencillo de usar y muy informativo: con pocas órdenes se obtiene el mapa de servicios de un equipo, y por eso es tanto una herramienta de auditoría "
                "como el primer paso de un atacante. La diferencia entre -sT y -sS es observable en los paquetes y en los registros de las aplicaciones. La detección de versiones depende de lo que "
                "el servicio declare, por lo que no es infalible: un banner falsificado engaña a la herramienta, como se comprobó en el laboratorio. Desde el punto de vista defensivo, la mejor "
                "estrategia combina minimizar la superficie expuesta, filtrar con un firewall y vigilar patrones de escaneo. Su uso es legítimo solo con autorización.", P),
      Paragraph("9. Glosario", H1),
      tbl([hdr("Término", "Definición"),
           [c("Puerto"), c("Número (0-65535) que identifica un servicio dentro de un equipo")],
           [c("Banner"), c("Texto con el que un servicio se presenta al conectarse, normalmente con nombre y versión")],
           [c("SYN / SYN-ACK / ACK / RST"), c("Indicadores TCP: iniciar, aceptar, confirmar y rechazar/cortar una conexión")],
           [c("NSE"), c("Nmap Scripting Engine: motor de scripts (Lua) de Nmap")],
           [c("IDS"), c("Sistema de detección de intrusiones (Snort, Suricata)")],
           [c("CVE"), c("Identificador público de una vulnerabilidad conocida")],
           [c("Loopback"), c("Interfaz virtual del propio equipo (127.0.0.1)")]], [4.5*cm, 12.5*cm]),
      Paragraph("10. Referencias", H1),
      Paragraph("[1] Lyon, G. <i>Nmap Network Scanning</i>. nmap.org/book/<br/>[2] Manual de referencia de Nmap. nmap.org/book/man.html<br/>"
                "[3] Nmap Scripting Engine. nmap.org/nsedoc/<br/>[4] scanme.nmap.org: política de uso del servidor de pruebas.<br/>"
                "[5] Suricata, documentación de reglas (threshold). docs.suricata.io", P),
      Paragraph("Anexo (solo referencia): carpeta evidencias (salidas .txt/.xml), figuras y scripts (objetivo_lab.py, generar_figuras.py, generar_pdfs.py, generar_presentacion.py).", CAP)]

doc = SimpleDocTemplate(os.path.join(BASE, "informe_CAI4_Nmap.pdf"), pagesize=A4, leftMargin=2*cm, rightMargin=2*cm,
                        topMargin=1.8*cm, bottomMargin=2*cm, title="CAI 4 - Nmap", author="Security Team 2")
doc.build(s, onFirstPage=footer, onLaterPages=footer); print("informe OK")
