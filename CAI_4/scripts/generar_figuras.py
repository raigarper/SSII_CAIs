"""Genera las figuras (PNG) del informe y de la presentacion en CAI_4/figuras."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "figuras"); os.makedirs(OUT, exist_ok=True)
EV = os.path.join(BASE, "evidencias")
NAVY, ACC, GREEN, RED, GREY, LIGHT = "#1f3a5f", "#d9822b", "#2e8b57", "#c0392b", "#6b7280", "#eef2f7"
plt.rcParams["font.family"] = "DejaVu Sans"

def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches="tight", facecolor="white"); plt.close(fig)

def rbox(ax, x, y, w, h, txt, fc=NAVY, tc="white", fs=11, bold=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fc, ec="none"))
    ax.text(x+w/2, y+h/2, txt, ha="center", va="center", color=tc, fontsize=fs, fontweight="bold" if bold else "normal")

def arrow(ax, p, q, color=GREY, lw=2, style="-|>"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=16, color=color, lw=lw))

# 1. Fases de un escaneo ---------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 4.4)); ax.set_xlim(0, 11); ax.set_ylim(0, 4.4); ax.axis("off")
steps = [("1. Descubrir\nhosts", "-sn"), ("2. Escanear\npuertos", "-sS / -sT / -sU"), ("3. Detectar\nservicio\ny versión", "-sV"),
         ("4. Detectar\nsistema\noperativo", "-O"), ("5. Scripts\nNSE", "--script")]
for i, (t, o) in enumerate(steps):
    x = 0.1 + i*2.18
    rbox(ax, x, 1.3, 1.85, 2.2, t, fc=NAVY if i != 4 else ACC, fs=12)
    ax.text(x+0.92, 0.7, o, ha="center", color=GREY, fontsize=11.5, family="monospace")
    if i < 4: arrow(ax, (x+1.88, 2.4), (x+2.15, 2.4))
save(fig, "f_fases.png")

# 2. Reconocimiento en el ciclo de un ataque ------------------------------
fig, ax = plt.subplots(figsize=(11, 4.2)); ax.set_xlim(0, 11); ax.set_ylim(0, 4.2); ax.axis("off")
ph = ["Reconoci-\nmiento", "Acceso\ninicial", "Explotación", "Persistencia", "Movimiento\nlateral", "Impacto"]
for i, t in enumerate(ph):
    x = 0.1 + i*1.8
    rbox(ax, x, 1.4, 1.55, 2.0, t, fc=ACC if i == 0 else "#9aa7b8", fs=11)
    if i < 5: arrow(ax, (x+1.58, 2.4), (x+1.78, 2.4))
ax.text(0.9, 0.7, "↑ aquí actúa Nmap", ha="center", color=ACC, fontsize=13, fontweight="bold")
save(fig, "f_ciclo.png")

# 3. Secuencias TCP: connect / SYN / cerrado ------------------------------
def seq(ax, title, rows, note, ncol):
    ax.set_xlim(0, 4); ax.set_ylim(0, 6); ax.axis("off")
    ax.text(2, 5.75, title, ha="center", fontsize=12, fontweight="bold", color=NAVY)
    rbox(ax, 0.1, 4.7, 1.2, 0.6, "Nmap", fs=10); rbox(ax, 2.7, 4.7, 1.2, 0.6, "Objetivo", fs=10)
    for x in (0.7, 3.3): ax.plot([x, x], [0.9, 4.7], color="#c5cbd3", lw=1.5, ls="--")
    y = 4.2
    for label, direction, col in rows:
        a, b = ((0.7, 3.3) if direction == ">" else (3.3, 0.7))
        arrow(ax, (a, y), (b, y), color=col, lw=2.2)
        ax.text(2, y+0.12, label, ha="center", fontsize=10.5, color=col, fontweight="bold")
        y -= 0.8
    ax.text(2, 0.35, note, ha="center", fontsize=9.5, color=ncol, style="italic")

fig, axs = plt.subplots(1, 3, figsize=(13, 4.6))
seq(axs[0], "TCP connect (-sT)", [("SYN", ">", NAVY), ("SYN/ACK", "<", GREEN), ("ACK", ">", NAVY), ("RST (cierra)", ">", GREY)],
    "Conexión completa: el servicio la registra", NAVY)
seq(axs[1], "SYN scan (-sS), puerto abierto", [("SYN", ">", NAVY), ("SYN/ACK", "<", GREEN), ("RST (sin ACK)", ">", RED)],
    "Half-open: nunca se establece", RED)
seq(axs[2], "SYN scan, puerto cerrado", [("SYN", ">", NAVY), ("RST/ACK", "<", RED)],
    "Sin servicio: respuesta inmediata", GREY)
fig.tight_layout(); save(fig, "f_handshake.png")

# 4. Estados de puerto ----------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 4.3)); ax.set_xlim(0, 11); ax.set_ylim(-0.3, 4.4); ax.axis("off")
rbox(ax, 0.1, 1.2, 1.8, 1.2, "Nmap", fs=14)
cases = [("open", "SYN/ACK", GREEN, 2.7), ("closed", "RST", RED, 1.3), ("filtered", "sin respuesta\n(firewall)", ACC, -0.1)]
for name, resp, col, yy in cases:
    ax.add_patch(FancyBboxPatch((5.7, yy+0.55), 2.1, 0.8, boxstyle="round,pad=0.02,rounding_size=0.1", fc=col, ec="none"))
    ax.text(6.75, yy+0.95, name, ha="center", va="center", color="white", fontsize=13, fontweight="bold")
    arrow(ax, (1.95, 1.8), (2.4, yy+0.95) if False else (5.6, yy+0.95), color=col, lw=2)
    ax.text(3.75, (1.8 + yy+0.95)/2 + 0.28, "SYN -> " + resp.split("\n")[0], ha="center", fontsize=10, color=col, fontweight="bold")
    ax.text(8.0, yy+0.95, {"open": "Hay un servicio escuchando", "closed": "Alcanzable, sin servicio",
                           "filtered": "Un filtro descarta las sondas"}[name], va="center", fontsize=10.5, color="#333")
save(fig, "f_estados.png")

# 5. Laboratorio ----------------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 4.2)); ax.set_xlim(0, 11); ax.set_ylim(0, 4.2); ax.axis("off")
rbox(ax, 0.1, 1.4, 2.2, 1.4, "Equipo del\nSecurity Team\n(Nmap 7.80)", fs=11)
ax.add_patch(FancyBboxPatch((4.0, 2.35), 3.6, 1.7, boxstyle="round,pad=0.02,rounding_size=0.12", fc=LIGHT, ec=NAVY, lw=1.5))
ax.text(5.8, 3.85, "Objetivo local 127.0.0.1", ha="center", fontsize=11, fontweight="bold", color=NAVY)
for i, (p, s) in enumerate([("2121", "FTP\nProFTPD"), ("2222", "SSH\nOpenSSH"), ("8080", "HTTP\nApache")]):
    rbox(ax, 4.15+i*1.15, 2.5, 1.05, 1.0, f"{p}\n{s}", fc=ACC, fs=8, bold=True)
rbox(ax, 4.0, 0.2, 3.6, 1.2, "scanme.nmap.org\n45.33.32.156\n(autorizado)", fc="#9aa7b8", fs=10.5)
arrow(ax, (2.35, 2.3), (3.95, 3.0), color=NAVY, lw=2.2); arrow(ax, (2.35, 1.9), (3.95, 0.8), color=NAVY, lw=2.2)
ax.text(3.15, 3.0, "escaneos", fontsize=9.5, color=NAVY, rotation=18)
ax.text(8.0, 3.2, "Servidores Python que solo\nmuestran banners:\nno son vulnerables", fontsize=9.5, color=GREY, va="center")
ax.text(8.0, 0.8, "Internet: escaneo rápido\ny sin carga agresiva", fontsize=9.5, color=GREY, va="center")
save(fig, "f_lab.png")

# 6. Temporizacion --------------------------------------------------------
fig, ax = plt.subplots(figsize=(7, 3.6))
bars = ax.bar(["-T2\n(polite)", "-T3\n(normal)", "-T5\n(insane)"], [41.0, 0.7, 0.7], color=[ACC, NAVY, NAVY], width=0.55)
for b, v in zip(bars, [41.0, 0.7, 0.7]): ax.text(b.get_x()+b.get_width()/2, v*1.1, f"{v:g} s", ha="center", fontsize=12, fontweight="bold")
ax.set_yscale("log"); ax.set_ylim(0.3, 120); ax.set_ylabel("Tiempo, 100 puertos (s, escala log)")
for s in ("top", "right"): ax.spines[s].set_visible(False)
save(fig, "f_timing.png")

# 7. Defensa --------------------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 4.6)); ax.set_xlim(0, 11); ax.set_ylim(0, 4.6); ax.axis("off")
rbox(ax, 0.1, 1.7, 1.7, 1.5, "Escaneo\nentrante", fc=RED, fs=13)
rbox(ax, 2.6, 1.7, 1.9, 1.5, "Firewall\ndeny por\ndefecto", fs=12)
rbox(ax, 5.3, 1.7, 1.9, 1.5, "IDS / logs\n(umbrales)", fs=12)
rbox(ax, 8.0, 1.7, 1.9, 1.5, "Alerta y\nbloqueo\nde IP", fc=GREEN, fs=12)
for x in (1.85, 4.55, 7.25): arrow(ax, (x, 2.45), (x+0.7, 2.45), lw=2.4)
for x, t in ((3.55, "Reduce lo visible\nRate limit"), (6.25, "Muchos SYN a\nmuchos puertos"), (8.95, "fail2ban /\nportsentry")):
    ax.text(x, 0.85, t, ha="center", fontsize=11.5, color=GREY)
ax.text(5.5, 4.0, "Capas de defensa frente al reconocimiento", ha="center", fontsize=15, fontweight="bold", color=NAVY)
save(fig, "f_defensa.png")

# 8. Capturas estilo terminal con salidas reales ---------------------------
def term(name, title, lines):
    n = len(lines); fig = plt.figure(figsize=(10, 0.42*n+0.9)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.01, 0.01), 0.98, 0.98, boxstyle="round,pad=0,rounding_size=0.02", fc="#0f1720", ec="none", transform=ax.transAxes))
    for i, c in enumerate(("#ff5f56", "#ffbd2e", "#27c93f")):
        ax.add_patch(plt.Circle((0.035+i*0.025, 0.93), 0.009, color=c, transform=ax.transAxes))
    ax.text(0.5, 0.93, title, ha="center", va="center", color="#9aa7b8", fontsize=9, transform=ax.transAxes)
    for i, (txt, col) in enumerate(lines):
        ax.text(0.04, 0.84 - i*(0.76/max(n, 1)), txt, color=col, fontsize=10.5, family="monospace", va="center", transform=ax.transAxes)
    save(fig, name)

G, W_, Y, C = "#27c93f", "#e6edf3", "#ffbd2e", "#58a6ff"
term("t_version.png", "PowerShell - Nmap", [
    ("> nmap -sS -sV -p 1-10000 127.0.0.1", C), ("PORT     STATE SERVICE VERSION", W_),
    ("2121/tcp open  ftp     ProFTPD 1.3.3c", G), ("2222/tcp open  ssh     (protocol 2.0)", G),
    ("8080/tcp open  http    Apache httpd 2.2.8 ((Lab) Python/3.10.11)", G),
    ("135/tcp  open  msrpc   Microsoft Windows RPC", Y), ("445/tcp  open  microsoft-ds?", Y)])
term("t_scanme.png", "PowerShell - Nmap", [
    ("> nmap -sS -sV -T4 -F scanme.nmap.org", C), ("Nmap scan report for scanme.nmap.org (45.33.32.156)", W_),
    ("PORT   STATE SERVICE VERSION", W_), ("22/tcp open  ssh     OpenSSH 6.6.1p1 Ubuntu 2ubuntu2.13", G),
    ("53/tcp open  domain  (generic dns response: NOTIMP)", G), ("80/tcp open  http    Apache httpd 2.4.7 ((Ubuntu))", G),
    ("Service Info: OS: Linux", Y)])
term("t_trace.png", "PowerShell - Nmap --packet-trace", [
    ("> nmap -sS -p 2121,9999 --packet-trace --reason 127.0.0.1", C),
    ("SENT TCP 127.0.0.1:64547 > 127.0.0.1:2121  S  win=1024 <mss 1460>", W_),
    ("RCVD TCP 127.0.0.1:2121 > 127.0.0.1:64547  SA", G),
    ("RCVD TCP 127.0.0.1:64547 > 127.0.0.1:2121  R   (Nmap corta)", Y),
    ("RCVD TCP 127.0.0.1:9999 > 127.0.0.1:64547  RA  (cerrado)", "#ff7b72")])
term("t_nse.png", "PowerShell - Nmap NSE", [
    ("> nmap -sV -p 2121,2222,8080 --script banner,http-headers,http-title 127.0.0.1", C),
    ("2121/tcp open ftp  ProFTPD 1.3.3c", G), ("|_banner: 220 ProFTPD 1.3.3c Server (lab ST-2)", W_),
    ("8080/tcp open http Apache httpd 2.2.8 ((Lab) Python/3.10.11)", G),
    ("|_http-server-header: Apache/2.2.8 (Lab) Python/3.10.11", W_), ("|_http-title: Directory listing for /", W_)])
print("figuras OK:", sorted(os.listdir(OUT)))
