"""Genera presentacion_CAI4_Nmap.pptx y .pdf (mismo contenido, visual) a partir de las figuras."""
import os
from PIL import Image
from pptx import Presentation
from pptx.util import Cm, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import cm

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(BASE, "figuras")
SW, SH = 33.867, 19.05  # cm
NAVY, ACC, GREY = (0x1f, 0x3a, 0x5f), (0xd9, 0x82, 0x2b), (0x88, 0x88, 0x88)
IMG_BOX = (30.0, 11.6)   # ancho, alto max de la imagen (cm)
IMG_TOP = 3.1

# titulo, imagen (o None), lineas de apoyo (muy cortas)
SLIDES = [
    ("¿Qué es Nmap?", "f_ciclo.png", ["Mapea qué hay en una red: equipos, puertos y servicios", "Es la primera fase de un ataque… y de una auditoría"]),
    ("Qué hace, paso a paso", "f_fases.png", ["Cada fase se activa con una opción"]),
    ("Los tres estados de un puerto", "f_estados.png", ["Nmap deduce el estado solo por cómo responde el objetivo"]),
    ("Laboratorio", "f_lab.png", ["Todo local y legal: nada de redes ajenas"]),
    ("Demo 1: servicios y versiones", "t_version.png", ["Nmap se fía del banner: los servidores son falsos y los da por buenos"]),
    ("Demo 2: un objetivo real autorizado", "t_scanme.png", ["En 25 segundos: servicios, versiones y sistema operativo"]),
    ("Cómo se ve en la red", "f_handshake.png", ["-sS nunca completa la conexión; -sT sí"]),
    ("La huella que deja", "t_trace.png", ["Ventana 1024 y MSS 1460: firma típica de Nmap", "Muchos SYN a muchos puertos, y RST sin datos"]),
    ("Velocidad frente a sigilo", "f_timing.png", ["-T2 es ~60 veces más lento que -T3: evade umbrales, pero tarda"]),
    ("Defensa", "f_defensa.png", ["Reducir lo visible, detectar el patrón y bloquear", "Ocultar banners ayuda, pero no sustituye a parchear"]),
    ("Conclusiones", None, ["Con pocas órdenes se obtiene el mapa de servicios", "La versión depende de lo que declare el servicio", "Defensa: menos superficie, filtrado y vigilancia"]),
]

def fit(path, bw, bh):
    w, h = Image.open(path).size
    k = min(bw/w, bh/h); return w*k, h*k

# ---------------------------------------------------------------- PPTX
prs = Presentation(); prs.slide_width, prs.slide_height = Cm(SW), Cm(SH)
blank = prs.slide_layouts[6]

def rect(sl, x, y, w, h, rgb):
    s = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(x), Cm(y), Cm(w), Cm(h))
    s.line.fill.background(); s.fill.solid(); s.fill.fore_color.rgb = RGBColor(*rgb); return s

def tx(sl, x, y, w, h, lines, size, rgb=(0, 0, 0), bold=False, align=None, font="Calibri"):
    tb = sl.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h)); tf = tb.text_frame; tf.word_wrap = True
    for i, l in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if align: p.alignment = align
        r = p.add_run(); r.text = l; r.font.size = Pt(size); r.font.bold = bold; r.font.name = font; r.font.color.rgb = RGBColor(*rgb)
    return tb

# portada
sl = prs.slides.add_slide(blank); rect(sl, 0, 0, SW, SH, NAVY)
rect(sl, 2.5, 11.2, 6, 0.25, ACC)
tx(sl, 2.5, 5.2, 28, 3.5, ["Nmap"], 80, (255, 255, 255), True)
tx(sl, 2.5, 8.6, 28, 2, ["Reconocimiento de redes y cómo detectarlo"], 32, (255, 255, 255))
tx(sl, 2.5, 12.0, 28, 2, ["CAI 4 · Seguridad en Sistemas Informáticos y en Internet · Security Team 2"], 18, (0xdd, 0xdd, 0xdd))

for n, (title, img, lines) in enumerate(SLIDES, start=2):
    sl = prs.slides.add_slide(blank); rect(sl, 0, 0, SW, 2.4, NAVY); rect(sl, 0, 2.4, SW, 0.12, ACC)
    tx(sl, 1.5, 0.45, 30, 1.6, [title], 30, (255, 255, 255), True)
    cap_y = 15.0
    if img:
        p = os.path.join(FIG, img); w, h = fit(p, *IMG_BOX)
        sl.shapes.add_picture(p, Cm((SW-w)/2), Cm(IMG_TOP+(IMG_BOX[1]-h)/2), Cm(w), Cm(h)); cap_y = 15.0
        tx(sl, 1.5, cap_y, 30.8, 3, lines, 22, NAVY, False, PP_ALIGN.CENTER)
    else:
        for i, l in enumerate(lines):
            tx(sl, 3, 4.5+i*4.2, 28, 3, [l], 34, NAVY, True)
            rect(sl, 1.5, 4.7+i*4.2, 0.35, 1.9, ACC)
    tx(sl, 1.5, 18.1, 15, 0.8, ["SSII · CAI 4 · Nmap · Security Team 2"], 11, GREY)
    tx(sl, SW-3, 18.1, 1.5, 0.8, [str(n)], 11, GREY, align=PP_ALIGN.RIGHT)
prs.save(os.path.join(BASE, "presentacion_CAI4_Nmap.pptx"))

# ---------------------------------------------------------------- PDF
def rgb(t): return colors.Color(t[0]/255, t[1]/255, t[2]/255)
PW, PH = SW*cm, SH*cm
c = canvas.Canvas(os.path.join(BASE, "presentacion_CAI4_Nmap.pdf"), pagesize=(PW, PH)); c.setTitle("CAI 4 - Nmap")
def ctext(txt, x, y, size, col, bold=False, center=False):
    c.setFillColor(col); c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    (c.drawCentredString if center else c.drawString)(x, y, txt)

c.setFillColor(rgb(NAVY)); c.rect(0, 0, PW, PH, fill=1, stroke=0)
c.setFillColor(rgb(ACC)); c.rect(2.5*cm, PH-11.45*cm, 6*cm, 0.25*cm, fill=1, stroke=0)
ctext("Nmap", 2.5*cm, PH-8.2*cm, 80, colors.white, True)
ctext("Reconocimiento de redes y cómo detectarlo", 2.5*cm, PH-9.8*cm, 32, colors.white)
ctext("CAI 4 · Seguridad en Sistemas Informáticos y en Internet · Security Team 2", 2.5*cm, PH-13.0*cm, 18, colors.Color(.87, .87, .87))
c.showPage()
for n, (title, img, lines) in enumerate(SLIDES, start=2):
    c.setFillColor(rgb(NAVY)); c.rect(0, PH-2.4*cm, PW, 2.4*cm, fill=1, stroke=0)
    c.setFillColor(rgb(ACC)); c.rect(0, PH-2.52*cm, PW, 0.12*cm, fill=1, stroke=0)
    ctext(title, 1.5*cm, PH-1.65*cm, 30, colors.white, True)
    if img:
        p = os.path.join(FIG, img); w, h = fit(p, *IMG_BOX)
        c.drawImage(p, (SW-w)/2*cm, PH-(IMG_TOP+(IMG_BOX[1]-h)/2+h)*cm, w*cm, h*cm)
        for i, l in enumerate(lines): ctext(l, PW/2, PH-(15.9+i*1.2)*cm, 22, rgb(NAVY), center=True)
    else:
        for i, l in enumerate(lines):
            c.setFillColor(rgb(ACC)); c.rect(1.5*cm, PH-(6.6+i*4.2)*cm, 0.35*cm, 1.9*cm, fill=1, stroke=0)
            ctext(l, 3*cm, PH-(5.9+i*4.2)*cm, 30, rgb(NAVY), True)
    ctext("SSII · CAI 4 · Nmap · Security Team 2", 1.5*cm, 0.7*cm, 11, rgb(GREY))
    ctext(str(n), PW-1.5*cm, 0.7*cm, 11, rgb(GREY)); c.showPage()
c.save(); print("presentación OK:", len(SLIDES)+1, "diapositivas")
