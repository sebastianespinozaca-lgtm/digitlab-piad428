# -*- coding: utf-8 -*-
"""Genera DigitLab_Presentacion.pptx (8 diapositivas, 16:9)."""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE = Path(__file__).resolve().parent
ASSETS = BASE / "assets"
SALIDA = BASE / "DigitLab_Presentacion.pptx"

FONDO = RGBColor(0x06, 0x0A, 0x12)
PANEL = RGBColor(0x0B, 0x14, 0x22)
PANEL2 = RGBColor(0x0E, 0x1A, 0x2C)
LINEA = RGBColor(0x1B, 0x2C, 0x45)
TEXTO = RGBColor(0xE8, 0xF1, 0xFF)
TENUE = RGBColor(0x8B, 0xA2, 0xBF)
CYAN = RGBColor(0x4D, 0xE3, 0xFF)
CYAN2 = RGBColor(0x1C, 0x9F, 0xC9)
VIOLETA = RGBColor(0x9D, 0x7B, 0xFF)
AMBAR = RGBColor(0xFF, 0xB4, 0x54)
VERDE = RGBColor(0x46, 0xE0, 0xA0)

FUENTE = "Segoe UI"
MONO = "Consolas"

ANCHO = 13.333
ALTO = 7.5

prs = Presentation()
prs.slide_width = Inches(ANCHO)
prs.slide_height = Inches(ALTO)
BLANCA = prs.slide_layouts[6]

prs.core_properties.title = "DigitLab: reconocimiento de dígitos con una red neuronal en Java"
prs.core_properties.author = "Proyecto PIAD-428 - SENATI"
prs.core_properties.subject = "Inteligencia Artificial con Machine Learning en Java"
prs.core_properties.keywords = "MNIST, red neuronal, Java, machine learning"


def nueva():
    s = prs.slides.add_slide(BLANCA)
    rect(s, 0, 0, ANCHO, ALTO, FONDO)
    return s


def rect(s, x, y, w, h, relleno, borde=None, radio=None, linea=1):
    forma = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radio else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h))
    if radio:
        forma.adjustments[0] = radio
    forma.fill.solid()
    forma.fill.fore_color.rgb = relleno
    if borde:
        forma.line.color.rgb = borde
        forma.line.width = Pt(linea)
    else:
        forma.line.fill.background()
    forma.shadow.inherit = False
    return forma


def texto(s, x, y, w, h, contenido, size=14, color=TEXTO, bold=False,
          font=FUENTE, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
          line=1.0, italic=False, spc=None):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line
    r = p.add_run()
    r.text = contenido
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    if spc is not None:
        r._r.get_or_add_rPr().set("spc", str(spc))
    return tf


def parrafos(s, x, y, w, h, lineas, size=13, color=TEXTO, font=FUENTE,
             space=4, line=1.15, anchor=MSO_ANCHOR.TOP):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, linea in enumerate(lineas):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space)
        p.line_spacing = line
        r = p.add_run()
        r.text = linea
        r.font.name = font
        r.font.size = Pt(size)
        r.font.color.rgb = color
    return tf


def kicker(s, numero, texto_kicker):
    texto(s, 0.85, 0.52, 8, 0.3, f"{numero} · {texto_kicker}", 10.5,
          CYAN, True, spc=180)


def titulo(s, contenido, size=38, y=0.9, w=11.6):
    texto(s, 0.85, y, w, 1.0, contenido, size, TEXTO, True, line=1.02)


def pie(s, numero):
    rect(s, 0, 7.14, ANCHO, 0.01, LINEA)
    texto(s, 0.85, 7.2, 5, 0.22, "DIGITLAB · PIAD-428", 8, TENUE, spc=100)
    texto(s, 11.4, 7.2, 1.1, 0.22, f"{numero:02d} / 08", 8, TENUE,
          align=PP_ALIGN.RIGHT, font=MONO)


def chip(s, x, y, w, contenido, color=CYAN):
    rect(s, x, y, w, 0.42, PANEL2, LINEA, radio=0.5)
    texto(s, x, y + 0.09, w, 0.24, contenido, 10.5, color, True,
          align=PP_ALIGN.CENTER)


def numero_grande(s, x, y, w, valor, etiqueta, detalle, color=CYAN):
    texto(s, x, y, w, 0.65, valor, 40, color, True, line=0.95)
    texto(s, x, y + 0.72, w, 0.3, etiqueta, 11.5, TEXTO, True)
    texto(s, x, y + 1.04, w, 0.5, detalle, 10.5, TENUE, line=1.15)


# ------------------------------------------------------------------ 01
s = nueva()
imagen = ASSETS / "portada_digitos.png"
s.shapes.add_picture(str(imagen), Inches(7.02), Inches(1.32),
                     width=Inches(5.55))
texto(s, 0.85, 0.92, 6, 0.3,
      "PIAD-428 · MACHINE LEARNING EN JAVA", 10.5, CYAN, True, spc=200)

tb = s.shapes.add_textbox(Inches(0.8), Inches(1.42), Inches(6.2), Inches(1.3))
tf = tb.text_frame
tf.word_wrap = True
tf.margin_left = 0
tf.margin_top = 0
p = tf.paragraphs[0]
for trozo, color in (("DIGIT", TEXTO), ("LAB", CYAN)):
    r = p.add_run()
    r.text = trozo
    r.font.name = FUENTE
    r.font.size = Pt(66)
    r.font.bold = True
    r.font.color.rgb = color
    r._r.get_or_add_rPr().set("spc", "150")

texto(s, 0.85, 3.02, 5.75, 1.5,
      "Reconocer dígitos manuscritos con una red neuronal escrita desde cero "
      "en Java. Sin TensorFlow, sin Weka, sin atajos.", 18, TENUE, line=1.32)

chip(s, 0.85, 4.78, 1.55, "98,03 % exactitud")
chip(s, 2.52, 4.78, 1.5, "784 – 128 – 10")
chip(s, 4.14, 4.78, 2.05, "Java 8 · sin dependencias")

rect(s, 0.85, 6.45, 11.6, 0.012, LINEA)
texto(s, 0.85, 6.62, 5, 0.3, "SENATI · 2026", 11, TEXTO, True, spc=80)
texto(s, 7.4, 6.62, 5.05, 0.3, "Proyecto extra · presentación en video", 11,
      TENUE, align=PP_ALIGN.RIGHT)

# ------------------------------------------------------------------ 02
s = nueva()
kicker(s, "01", "EL RETO")
titulo(s, "Que la máquina lea lo que escribimos")
texto(s, 0.85, 1.95, 10.9, 1.25,
      "Clasificar un dígito es trivial para una persona y difícil para una "
      "computadora: el mismo 7 puede ocupar cualquier posición, tamaño o "
      "inclinación. La red debe aprender la forma, no la posición.", 17, TENUE,
      line=1.35)

datos = [
    ("10", "clases", "Del 0 al 9. Una salida por dígito, con softmax.", CYAN),
    ("70 000", "imágenes", "28 × 28 píxeles en escala de grises (MNIST).", VIOLETA),
    ("0", "librerías", "Todo el algoritmo está escrito a mano en Java 8.", AMBAR),
]
for i, (valor, etiqueta, detalle, color) in enumerate(datos):
    x = 0.85 + i * 3.95
    rect(s, x, 3.55, 3.7, 2.25, PANEL, LINEA, radio=0.05)
    rect(s, x, 3.55, 0.06, 2.25, color)
    texto(s, x + 0.28, 3.75, 3.1, 0.75, valor, 36, color, True, line=0.95)
    texto(s, x + 0.28, 4.52, 3.1, 0.3, etiqueta, 13, TEXTO, True)
    texto(s, x + 0.28, 4.86, 3.15, 0.8, detalle, 10.5, TENUE, line=1.2)

texto(s, 0.85, 6.25, 11.6, 0.4,
      "El objetivo no es solo acertar: es recorrer el ciclo completo de "
      "machine learning dentro de Java.", 12.5, CYAN, True)
pie(s, 2)

# ------------------------------------------------------------------ 03
s = nueva()
kicker(s, "02", "DATOS Y PREPROCESADO")
titulo(s, "Del píxel a la entrada de la red")

pasos = [
    ("01", "Recortar", "Se elimina el fondo y se ajusta la caja del trazo."),
    ("02", "Escalar", "El lado mayor baja a 20 px sin deformar el dígito."),
    ("03", "Centrar", "El centro de masa queda en el centro del lienzo."),
    ("04", "Normalizar", "784 valores entre 0 y 1, listos para la primera capa."),
]
for i, (num, titulo_paso, detalle) in enumerate(pasos):
    y = 1.85 + i * 1.14
    rect(s, 0.85, y, 0.44, 0.44, PANEL2, LINEA, radio=0.5)
    texto(s, 0.85, y + 0.1, 0.44, 0.25, num, 9.5, CYAN, True,
          align=PP_ALIGN.CENTER, font=MONO)
    texto(s, 1.48, y - 0.02, 2.1, 0.3, titulo_paso, 13.5, TEXTO, True)
    texto(s, 1.48, y + 0.3, 4.7, 0.5, detalle, 11.5, TENUE, line=1.2)

s.shapes.add_picture(str(ASSETS / "digito_28.png"), Inches(7.45),
                     Inches(1.5), width=Inches(2.9))
texto(s, 7.45, 4.48, 3.2, 0.3, "28 × 28 = 784 entradas", 11, CYAN, True,
      font=MONO)

texto(s, 7.45, 4.95, 4.3, 0.3, "70 000 imágenes repartidas así:", 11,
      TEXTO, True)
segmentos = [
    (5.0 * 55 / 70, CYAN, "55 000", "entrenamiento"),
    (5.0 * 5 / 70, AMBAR, "5 000", "validación"),
    (5.0 * 10 / 70, VIOLETA, "10 000", "prueba"),
]
x = 7.45
for ancho, color, valor, etiqueta in segmentos:
    rect(s, x, 5.35, ancho, 0.34, color)
    x += ancho
leyenda = [
    (CYAN, "55 000 entrenamiento", 7.45),
    (AMBAR, "5 000 validación", 9.15),
    (VIOLETA, "10 000 prueba", 10.55),
]
for color, etiqueta, x in leyenda:
    rect(s, x, 5.93, 0.1, 0.1, color)
    texto(s, x + 0.18, 5.85, 1.55, 0.25, etiqueta, 9.5, TENUE)
texto(s, 7.45, 6.55, 4.4, 0.3,
      "La prueba se toca una sola vez, al final.", 10.5, CYAN)
pie(s, 3)

# ------------------------------------------------------------------ 04
s = nueva()
kicker(s, "03", "EL MODELO")
titulo(s, "Tres capas, 101 770 parámetros")

capas = [
    ("ENTRADA", "784", "28 × 28 píxeles", 0.85, CYAN),
    ("OCULTA", "128", "ReLU · 100 352 pesos", 4.94, VIOLETA),
    ("SALIDA", "10", "softmax · 1 280 pesos", 9.02, AMBAR),
]
for etiqueta, valor, detalle, x, color in capas:
    rect(s, x, 2.05, 3.05, 2.15, PANEL, LINEA, radio=0.05)
    texto(s, x + 0.26, 2.24, 2.6, 0.3, etiqueta, 9.5, TENUE, True, spc=160)
    texto(s, x + 0.26, 2.56, 2.6, 0.8, valor, 46, color, True, line=0.95)
    texto(s, x + 0.26, 3.5, 2.6, 0.3, detalle, 10.5, TENUE)

for x in (4.18, 8.26):
    texto(s, x, 2.82, 0.55, 0.5, "→", 26, CYAN, True,
          align=PP_ALIGN.CENTER)

texto(s, 0.85, 4.55, 11.6, 0.35,
      "100 352 pesos (784×128)  +  128 sesgos  +  1 280 pesos (128×10)  +  "
      "10 sesgos  =  101 770", 12, CYAN, font=MONO)

explicaciones = [
    ("ReLU", "Max(0, z). Aporta no linealidad y mantiene el entrenamiento estable."),
    ("Softmax", "Convierte las 10 salidas en probabilidades que suman 1."),
    ("Entropía cruzada", "Penaliza con fuerza cuando la clase correcta recibe poca probabilidad."),
]
for i, (titulo_exp, detalle) in enumerate(explicaciones):
    x = 0.85 + i * 3.95
    rect(s, x, 5.35, 3.7, 1.35, PANEL, LINEA, radio=0.05)
    texto(s, x + 0.22, 5.5, 3.2, 0.3, titulo_exp, 12, CYAN, True)
    texto(s, x + 0.22, 5.84, 3.25, 0.75, detalle, 9.5, TENUE, line=1.2)
pie(s, 4)

# ------------------------------------------------------------------ 05
s = nueva()
kicker(s, "04", "ENTRENAMIENTO")
titulo(s, "Diez épocas, cincuenta segundos")

hiper = [
    ("Épocas", "10"),
    ("Mini-lote", "32"),
    ("Tasa de aprendizaje", "0,05 · decae 8 % por época"),
    ("Momento", "0,9"),
    ("Regularización L2", "1 × 10⁻⁴"),
    ("Inicialización", "He · semilla 428"),
]
y = 1.78
for etiqueta, valor in hiper:
    texto(s, 0.85, y, 2.4, 0.28, etiqueta, 10.5, TENUE)
    texto(s, 3.15, y, 2.65, 0.28, valor, 10.5, TEXTO, True,
          align=PP_ALIGN.RIGHT)
    rect(s, 0.85, y + 0.34, 4.95, 0.008, LINEA)
    y += 0.47

rect(s, 6.15, 1.8, 6.35, 2.45, PANEL, LINEA, radio=0.05)
rect(s, 6.15, 1.8, 0.05, 2.45, CYAN)
codigo = [
    "for (int ep = 0; ep < epocas; ep++) {",
    "    barajar(orden);",
    "    for (cada lote de 32) {",
    "        adelante(x);              // ReLU + softmax",
    "        acumularGradientes(y);   // retropropagación",
    "        actualizar(lr, l2, 0.9); // SGD + momento",
    "    }",
    "    lr *= 0.92f;",
    "}",
]
parrafos(s, 6.42, 1.98, 5.8, 2.15, codigo, 10, TEXTO, font=MONO, space=1,
         line=1.12)

s.shapes.add_picture(str(ASSETS / "curvas.png"), Inches(0.85),
                     Inches(4.72), width=Inches(11.2))
texto(s, 0.85, 6.92, 11.2, 0.2,
      "La validación elige la mejor época; la prueba solo se usa al final.",
      9, TENUE)
pie(s, 5)

# ------------------------------------------------------------------ 06
s = nueva()
kicker(s, "05", "RESULTADOS")
titulo(s, "98 de cada 100 dígitos, bien")

texto(s, 0.85, 1.9, 5.2, 0.9, "98,03 %", 54, CYAN, True, line=0.95)
texto(s, 0.85, 2.78, 5.2, 0.35, "exactitud en 10 000 imágenes no vistas",
      12, TEXTO)
texto(s, 0.85, 3.12, 5.2, 0.3, "9 803 aciertos · 197 errores", 11, TENUE)

rect(s, 0.85, 3.75, 2.35, 1.25, PANEL, LINEA, radio=0.05)
texto(s, 1.05, 3.9, 2.0, 0.25, "F1 MACRO", 9, TENUE, True, spc=120)
texto(s, 1.05, 4.18, 2.0, 0.5, "0,9802", 22, VIOLETA, True)
rect(s, 3.35, 3.75, 2.35, 1.25, PANEL, LINEA, radio=0.05)
texto(s, 3.55, 3.9, 2.0, 0.25, "MEJOR VALIDACIÓN", 9, TENUE, True, spc=120)
texto(s, 3.55, 4.18, 2.0, 0.5, "98,26 %", 22, AMBAR, True)

s.shapes.add_picture(str(ASSETS / "matriz.png"), Inches(6.3),
                     Inches(1.75), width=Inches(6.25))
texto(s, 6.3, 4.28, 6.25, 0.3,
      "Matriz de confusión · filas reales, columnas predichas", 9.5, TENUE)

texto(s, 0.85, 5.5, 11.65, 1.2,
      "Los errores se concentran en formas parecidas: 4 ↔ 9, 3 → 5 y 6 → 4. "
      "La red no entiende el número: aprende patrones de píxeles.", 15, TEXTO,
      line=1.35)
texto(s, 0.85, 6.35, 11.65, 0.3,
      "F1 alto y parejo en las diez clases: no hay una clase que sostenga sola "
      "el resultado.", 10.5, TENUE)
pie(s, 6)

# ------------------------------------------------------------------ 07
s = nueva()
kicker(s, "06", "DEMO EN VIVO")
titulo(s, "Dibuja y mira las probabilidades", size=34, y=0.82)
s.shapes.add_picture(str(ASSETS / "demo_web.png"), Inches(0.55),
                     Inches(1.5), width=Inches(6.55))

pasos_demo = [
    ("1", "Dibuja", "Un trazo en el lienzo de 28 × 28."),
    ("2", "Normaliza", "Recorta, escala a 20 × 20 y centra por masa."),
    ("3", "Predice", "784 → 128 → 10 y softmax reparte la probabilidad."),
]
for i, (num, titulo_paso, detalle) in enumerate(pasos_demo):
    y = 1.65 + i * 1.05
    rect(s, 7.72, y, 0.4, 0.4, PANEL2, LINEA, radio=0.5)
    texto(s, 7.72, y + 0.08, 0.4, 0.25, num, 9.5, CYAN, True,
          align=PP_ALIGN.CENTER, font=MONO)
    texto(s, 8.3, y - 0.02, 2.0, 0.3, titulo_paso, 12.5, TEXTO, True)
    texto(s, 8.3, y + 0.3, 4.2, 0.55, detalle, 10, TENUE, line=1.2)

rect(s, 7.72, 4.9, 4.85, 1.15, PANEL, LINEA, radio=0.05)
rect(s, 7.72, 4.9, 0.05, 1.15, AMBAR)
texto(s, 7.95, 5.02, 4.45, 0.28, "EL MODELO SE ENTRENÓ EN JAVA", 9, AMBAR,
      True, spc=100)
texto(s, 7.95, 5.33, 4.4, 0.65,
      "La web solo ejecuta la propagación con los pesos exportados en base64.",
      10, TENUE, line=1.2)

texto(s, 7.72, 6.35, 4.85, 0.5,
      "Dibuja un 3, un 7 y prueba una muestra fallida.", 10.5, CYAN, True,
      line=1.2)
pie(s, 7)

# ------------------------------------------------------------------ 08
s = nueva()
kicker(s, "CIERRE", "CONCLUSIONES")
titulo(s, "Lo que me llevo", size=42, y=0.9)

items = [
    ("01", "La matemática visible",
     "Propagación, gradientes y softmax implementados paso a paso, sin cajas negras."),
    ("02", "El ciclo completo",
     "Datos, preprocesado, entrenamiento, métricas y una demo que cualquiera puede usar."),
    ("03", "Medir antes de presumir",
     "Validación para decidir, prueba para reportar y errores analizados, no escondidos."),
]
for i, (num, titulo_item, detalle) in enumerate(items):
    y = 2.0 + i * 1.35
    rect(s, 0.85, y, 0.44, 0.44, PANEL2, LINEA, radio=0.5)
    texto(s, 0.85, y + 0.1, 0.44, 0.25, num, 9, CYAN, True,
          align=PP_ALIGN.CENTER, font=MONO)
    texto(s, 1.5, y - 0.03, 6.9, 0.32, titulo_item, 15, TEXTO, True)
    texto(s, 1.5, y + 0.33, 6.9, 0.6, detalle, 11, TENUE, line=1.25)

rect(s, 8.55, 1.95, 4.0, 3.3, PANEL, LINEA, radio=0.05)
rect(s, 8.55, 1.95, 0.05, 3.3, VIOLETA)
texto(s, 8.8, 2.12, 3.5, 0.3, "SIGUIENTE PASO", 9.5, VIOLETA, True, spc=140)
parrafos(s, 8.8, 2.5, 3.45, 2.4, [
    "Red convolucional simple.",
    "Aumento de datos: rotaciones y traslaciones.",
    "Calibración para detectar dígitos ambiguos.",
], 11, TENUE, space=10, line=1.25)

rect(s, 0.85, 5.75, 11.6, 1.15, PANEL, LINEA, radio=0.04)
texto(s, 1.1, 5.9, 4, 0.25, "REPOSITORIO", 9, TENUE, True, spc=140)
texto(s, 1.1, 6.18, 6.2, 0.3,
      "github.com/sebastianespinozaca-lgtm/digitlab-piad428", 10.5, CYAN,
      font=MONO)
texto(s, 7.5, 5.9, 4.6, 0.25, "DEMO", 9, TENUE, True, spc=140)
texto(s, 7.5, 6.18, 4.8, 0.3,
      "sebastianespinozaca-lgtm.github.io/digitlab-piad428/web/", 9.5, CYAN,
      font=MONO)
pie(s, 8)

prs.save(SALIDA)
print("Guardado:", SALIDA, "diapositivas:", len(prs.slides))
