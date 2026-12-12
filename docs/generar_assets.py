# -*- coding: utf-8 -*-
"""Genera las imagenes que usa la presentacion de DigitLab."""
import base64
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

BASE = Path(__file__).resolve().parent
ASSETS = BASE / "assets"
ASSETS.mkdir(exist_ok=True)

FUENTE = BASE.parent / "web" / "modelo.js"
texto = FUENTE.read_text(encoding="utf-8")

patron = re.compile(
    r'\{d: (\d), pred: (\d), conf: ([0-9.]+), pixeles: "([^"]+)"\}')
muestras = []
for m in patron.finditer(texto):
    d, pred, conf, b64 = int(m.group(1)), int(m.group(2)), float(m.group(3)), m.group(4)
    pixeles = base64.b64decode(b64)
    assert len(pixeles) == 784, len(pixeles)
    muestras.append((d, pred, conf, pixeles))

print("muestras:", len(muestras))

FONDO = (11, 20, 34)
BORDE = (27, 44, 69)
CYAN = (77, 227, 255)


def imagen_digito(pixeles, lado=28):
    img = Image.new("RGB", (lado, lado), (0, 0, 0))
    img.putdata([(p, p, p) for p in pixeles])
    return img


# --------------------------------------------------------- tira para portada
def tira_portada(nombres):
    por_digito = {}
    for d, pred, conf, pixeles in muestras:
        if d == pred:
            por_digito.setdefault(d, []).append(pixeles)

    elegidos = []
    for d in nombres:
        elegidos.append((d, por_digito[d][0]))

    ancho_t, alto_t = 290, 320
    gap = 22
    cols, filas = 3, 2
    W = cols * ancho_t + (cols + 1) * gap
    H = filas * alto_t + (filas + 1) * gap
    lienzo = Image.new("RGB", (W, H), (6, 10, 18))
    dibujo = ImageDraw.Draw(lienzo)

    for i, (d, pixeles) in enumerate(elegidos):
        col = i % cols
        fil = i // cols
        x = gap + col * (ancho_t + gap)
        y = gap + fil * (alto_t + gap)
        dibujo.rounded_rectangle([x, y, x + ancho_t, y + alto_t],
                                 radius=26, fill=FONDO, outline=BORDE, width=2)
        mascara = Image.frombytes("L", (28, 28), pixeles).resize(
            (180, 180), Image.LANCZOS)
        # halo cyan suave
        halo = Image.new("RGBA", (180, 180), (0, 0, 0, 0))
        halo.putalpha(mascara.filter(ImageFilter.GaussianBlur(10)))
        halo = Image.composite(Image.new("RGBA", (180, 180), CYAN + (110,)),
                               Image.new("RGBA", (180, 180), (0, 0, 0, 0)),
                               halo.getchannel("A"))
        lienzo.paste(halo, (x + (ancho_t - 180) // 2, y + 62), halo)
        blanco = Image.new("RGB", (180, 180), (255, 255, 255))
        lienzo.paste(blanco, (x + (ancho_t - 180) // 2, y + 62), mascara)

    lienzo.save(ASSETS / "portada_digitos.png")
    print("portada_digitos.png", lienzo.size)


# ------------------------------------------------------ rejilla 28 x 28
def rejilla(nombre, indice=0):
    d, pred, conf, pixeles = muestras[indice]
    celda = 18
    lado = 28
    margen = 26
    W = lado * celda + margen * 2
    H = lado * celda + margen * 2
    img = Image.new("RGB", (W, H), (6, 10, 18))
    dib = ImageDraw.Draw(img)
    for y in range(lado):
        for x in range(lado):
            v = pixeles[y * lado + x]
            if v == 0:
                color = (8, 15, 26)
            else:
                color = (v, v, v)
            x0 = margen + x * celda
            y0 = margen + y * celda
            dib.rectangle([x0, y0, x0 + celda - 1, y0 + celda - 1], fill=color)
    for k in range(lado + 1):
        p = margen + k * celda
        dib.line([(margen, p), (W - margen, p)], fill=(30, 52, 80))
        dib.line([(p, margen), (p, H - margen)], fill=(30, 52, 80))
    dib.rectangle([margen, margen, W - margen, H - margen],
                  outline=(77, 227, 255, 90), width=2)
    img.save(ASSETS / "digito_28.png")
    print("digito_28.png", img.size, "clase", d)


# --------------------------------------------------------- recortes de web
CAPTURAS = BASE.parent / "capturas"
PC = CAPTURAS / "captura_pc.png"
DEMO = CAPTURAS / "demo_trazo.png"
if PC.exists():
    web = Image.open(PC)
    recortes = {
        "curvas.png": (110, 2018, 1330, 2250),
        "matriz.png": (112, 3182, 1328, 3650),
    }
    for nombre, caja in recortes.items():
        web.crop(caja).save(ASSETS / nombre)
        print(nombre, web.crop(caja).size)
if DEMO.exists():
    demo = Image.open(DEMO)
    caja = (85, 95, 1355, 1130)
    demo.crop(caja).save(ASSETS / "demo_web.png")
    print("demo_web.png", demo.crop(caja).size)

tira_portada([3, 0, 7, 4, 1, 9])
rejilla("digito_28.png", 0)


# --------------------------------------------------- errores del modelo
def errores():
    fallos = [m for m in muestras if m[0] != m[1]][:3]
    for i, (d, pred, conf, pixeles) in enumerate(fallos):
        lado = 28
        escala = 6
        img = Image.new("RGB", (lado * escala, lado * escala), (8, 14, 24))
        mascara = Image.frombytes("L", (lado, lado), pixeles).resize(
            (lado * escala, lado * escala), Image.LANCZOS)
        img.paste(Image.new("RGB", img.size, (255, 255, 255)), (0, 0), mascara)
        img.save(ASSETS / f"error_{i + 1}.png")
        print(f"error_{i + 1}.png real {d} pred {pred} conf {conf}")


errores()


# ------------------------------------------------ matriz para el informe
def matriz_informe():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    datos = np.array(matriz_datos)
    fig, ax = plt.subplots(figsize=(7.8, 3.3), dpi=240)
    ax.imshow(datos, cmap="Blues", vmin=0, vmax=45, aspect="auto")
    for i in range(10):
        for j in range(10):
            valor = datos[i, j]
            color = "white" if valor > 40 else "#12202f"
            ax.text(j, i, str(valor), ha="center", va="center",
                    fontsize=7.2, color=color,
                    fontweight="bold" if i == j else "normal")
    ax.set_xticks(range(10))
    ax.set_yticks(range(10))
    ax.set_xlabel("Predicho", fontsize=8)
    ax.set_ylabel("Real", fontsize=8)
    ax.tick_params(labelsize=7)
    for lado in ax.spines.values():
        lado.set_visible(False)
    fig.tight_layout()
    fig.savefig(ASSETS / "matriz_informe.png", facecolor="white",
                bbox_inches="tight", pad_inches=0.14)
    plt.close(fig)
    print("matriz_informe.png")


matriz_datos = []
for m in re.finditer(r"matriz: \[(.*?)\n  \]", texto, re.S):
    for fila in re.findall(r"\[([0-9, ]+)\]", m.group(1)):
        valores = [int(x) for x in fila.split(",")]
        if len(valores) == 10:
            matriz_datos.append(valores)
if len(matriz_datos) == 10:
    matriz_informe()
