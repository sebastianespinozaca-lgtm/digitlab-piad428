# -*- coding: utf-8 -*-
"""Genera docs/informe.html a partir de las metricas exportadas por Java.

El PDF se obtiene imprimiendo ese HTML con Chrome en modo headless.
"""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
RAIZ = BASE.parent
MODELO = RAIZ / "web" / "modelo.js"
SALIDA = BASE / "informe.html"

texto = MODELO.read_text(encoding="utf-8")


def buscar(patron, grupo=1):
    m = re.search(patron, texto, re.S)
    if not m:
        raise SystemExit("No se encontro: " + patron)
    return m.group(grupo)


exactitud = float(buscar(r"exactitud: ([0-9.]+)"))
f1_macro = float(buscar(r"f1Macro: ([0-9.]+)"))
aciertos = int(buscar(r"aciertos: (\d+)"))
total = int(buscar(r"totalPrueba: (\d+)"))

historial = {}
for clave in ("perdida", "entrenamiento", "validacion", "segundos"):
    crudo = buscar(clave + r": \[([^\]]+)\]")
    historial[clave] = [float(x) for x in crudo.split(",")]

matriz = []
for fila in re.findall(r"\[([0-9, ]+)\]", buscar(r"matriz: \[(.*?)\n  \]")):
    valores = [int(x) for x in fila.split(",")]
    if len(valores) == 10:
        matriz.append(valores)
assert len(matriz) == 10, len(matriz)

por_clase = [
    (int(d), float(p), float(r), float(f))
    for d, p, r, f in re.findall(
        r"\{d: (\d), precision: ([0-9.]+), recall: ([0-9.]+), f1: ([0-9.]+)\}", texto)
]
assert len(por_clase) == 10, len(por_clase)

confusiones = []
for real in range(10):
    for pred in range(10):
        if real != pred and matriz[real][pred]:
            confusiones.append((matriz[real][pred], real, pred))
confusiones.sort(reverse=True)

mejor_val = max(historial["validacion"])
epoca_mejor = historial["validacion"].index(mejor_val) + 1
segundos_totales = sum(historial["segundos"])
error = 1.0 - exactitud
peor_clase = min(por_clase, key=lambda fila: fila[3])


def pct(valor, decimales=2):
    return f"{valor * 100:.{decimales}f}".replace(".", ",")


def decimal(valor, decimales=4):
    return f"{valor:.{decimales}f}".replace(".", ",")


def entero(valor):
    return f"{valor:,}".replace(",", " ")


muestras = [
    (int(d), int(pred), float(conf))
    for d, pred, conf in re.findall(
        r"\{d: (\d), pred: (\d), conf: ([0-9.]+),", texto)
]
fallos = [m for m in muestras if m[0] != m[1]][:3]
galeria = "\n".join(
    f"""<figure>
        <img src="assets/error_{i + 1}.png" alt="Dígito {d} clasificado como {pred}">
        <figcaption>real {d} · predicho {pred}
        <span class="tenue">({pct(conf, 1)} %)</span></figcaption>
      </figure>"""
    for i, (d, pred, conf) in enumerate(fallos)
)


filas_clase = "\n".join(
    f"""<tr><td class="d">{d}</td><td>{pct(p)} %</td><td>{pct(r)} %</td>
        <td class="f">{pct(f)} %</td></tr>"""
    for d, p, r, f in por_clase
)

filas_confusion = "\n".join(
    f"""<tr><td class="par">{real} → {pred}</td><td class="num">{n}</td>
        <td>{pct(n / sum(matriz[real]))} % de los {real}</td></tr>"""
    for n, real, pred in confusiones[:6]
)

filas_epoca = "\n".join(    f"""<tr><td class="d">{i + 1}</td><td>{historial['perdida'][i]:.4f}</td>
        <td>{pct(historial['entrenamiento'][i])} %</td>
        <td>{pct(historial['validacion'][i])} %</td>
        <td>{historial['segundos'][i]:.2f} s</td></tr>"""
    for i in range(len(historial["perdida"]))
)

HTML = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>DigitLab · Informe técnico</title>
<style>
  @page {{ size: A4; margin: 0; }}
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; padding: 0; }}
  body {{
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    color: #12202f; background: #fff; font-size: 10.5pt; line-height: 1.55;
    -webkit-print-color-adjust: exact; print-color-adjust: exact;
  }}
  .pagina {{
    width: 210mm; height: 297mm; padding: 20mm 19mm 16mm; position: relative;
    page-break-after: always; overflow: hidden;
  }}
  .pagina:last-child {{ page-break-after: auto; }}
  .kicker {{
    font-size: 8pt; letter-spacing: 0.16em; font-weight: 700;
    color: #0b93b5; text-transform: uppercase; margin: 0 0 6mm;
  }}
  h1 {{ font-size: 34pt; line-height: 1.02; margin: 0 0 5mm; letter-spacing: -0.02em; }}
  h1 .acento {{ color: #0b93b5; }}
  h2 {{
    font-size: 19pt; line-height: 1.1; margin: 0 0 4mm; letter-spacing: -0.01em;
  }}
  h3 {{ font-size: 11pt; margin: 0 0 2mm; }}
  p {{ margin: 0 0 3.5mm; }}
  .entradilla {{ font-size: 12pt; color: #4b6076; line-height: 1.45; }}
  .tenue {{ color: #6b8199; }}
  .pequeno {{ font-size: 9pt; }}
  strong {{ color: #0a1622; }}
  em {{ color: #0b7f9c; font-style: normal; font-weight: 600; }}

  .linea {{ height: 1px; background: #dbe4ee; margin: 5mm 0; }}
  .linea-corta {{ height: 2px; width: 22mm; background: #0b93b5; margin: 0 0 5mm; }}

  .cifras {{ display: flex; gap: 9mm; margin: 7mm 0 0; }}
  .cifra {{ flex: 1; }}
  .cifra .valor {{ font-size: 25pt; font-weight: 700; color: #0b7f9c; line-height: 1; }}
  .cifra .rotulo {{ font-size: 8pt; letter-spacing: 0.08em; text-transform: uppercase;
                    color: #6b8199; margin-top: 2mm; }}

  .portada {{ background: #060a12; color: #eaf3ff; }}
  .portada .kicker {{ color: #4de3ff; }}
  .portada h1 {{ color: #fff; font-size: 44pt; }}
  .portada h1 .acento {{ color: #4de3ff; }}
  .portada .entradilla {{ color: #9fb4cc; max-width: 118mm; }}
  .portada .cifra .valor {{ color: #4de3ff; }}
  .portada .cifra .rotulo {{ color: #7d93ad; }}
  .portada .pie-portada {{
    position: absolute; left: 19mm; right: 19mm; bottom: 16mm;
    border-top: 1px solid #1b2c45; padding-top: 4mm;
    display: flex; justify-content: space-between; font-size: 8.5pt; color: #8ba2bf;
  }}
  .tira {{ margin-top: 12mm; }}
  .tira img {{ width: 100%; display: block; border-radius: 3mm; }}

  table {{ width: 100%; border-collapse: collapse; font-size: 9.5pt; }}
  th {{
    text-align: left; font-size: 7.5pt; letter-spacing: 0.1em; text-transform: uppercase;
    color: #6b8199; border-bottom: 1px solid #c9d6e4; padding: 0 2mm 2mm; font-weight: 700;
  }}
  td {{ padding: 1.4mm 2mm; border-bottom: 1px solid #e8eef5; }}
  td.d {{ font-weight: 700; color: #0b7f9c; width: 8mm; }}
  td.f {{ font-weight: 600; }}
  td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  td.par {{ font-weight: 700; color: #12202f; }}
  tr:last-child td {{ border-bottom: none; }}

  .panel {{ background: #f4f8fc; border: 1px solid #dbe4ee; border-radius: 3mm;
            padding: 5mm; }}
  .panel-oscuro {{ background: #0b1422; border-radius: 3mm; padding: 5mm; color: #dbe7f5; }}

  .rejilla {{ display: flex; gap: 7mm; }}
  .rejilla > div {{ flex: 1; }}

  .pasos {{ counter-reset: paso; margin: 0; padding: 0; list-style: none; }}
  .pasos li {{ position: relative; padding-left: 11mm; margin-bottom: 4mm; }}
  .pasos li::before {{
    counter-increment: paso; content: counter(paso, decimal-leading-zero);
    position: absolute; left: 0; top: 0.4mm; width: 7mm; height: 7mm;
    border-radius: 50%; background: #e6f6fb; color: #0b7f9c;
    font-size: 8pt; font-weight: 700; display: flex; align-items: center;
    justify-content: center;
  }}
  .pasos b {{ display: block; color: #0a1622; }}

  figure {{ margin: 0; }}
  figure img {{ width: 100%; display: block; border-radius: 2.5mm; }}
  figcaption {{ font-size: 8pt; color: #6b8199; margin-top: 2mm; }}

  .diagrama {{ display: flex; align-items: center; gap: 4mm; margin: 6mm 0; }}
  .capa {{ flex: 1; border: 1px solid #dbe4ee; border-radius: 3mm; padding: 4mm;
           background: #f8fbfe; }}
  .capa .rotulo {{ font-size: 7pt; letter-spacing: 0.12em; color: #6b8199;
                   text-transform: uppercase; }}
  .capa .n {{ font-size: 26pt; font-weight: 700; line-height: 1.05; color: #0b7f9c; }}
  .capa .detalle {{ font-size: 8pt; color: #6b8199; }}
  .flecha {{ color: #0b93b5; font-size: 16pt; }}

  code, pre {{ font-family: Consolas, "Courier New", monospace; }}
  pre {{
    background: #0b1422; color: #cfe0f2; border-radius: 3mm; padding: 4mm 5mm;
    font-size: 8.5pt; line-height: 1.5; margin: 0; overflow: hidden;
  }}
  pre .c {{ color: #6f8aa8; }}
  pre .k {{ color: #7cc7ff; }}
  p code {{ background: #eef4fa; padding: 0.3mm 1.2mm; border-radius: 1mm;
            font-size: 9pt; color: #0b5f78; }}

  .formula {{
    background: #f4f8fc; border-left: 3px solid #0b93b5; padding: 3.5mm 5mm;
    font-family: Consolas, monospace; font-size: 9.5pt; margin: 0 0 3mm;
  }}
  .formula .nota {{ display: block; font-family: "Segoe UI", sans-serif;
                    font-size: 8.5pt; color: #6b8199; margin-top: 1.5mm; }}

  .pie {{
    position: absolute; left: 19mm; right: 19mm; bottom: 10mm;
    border-top: 1px solid #e2eaf3; padding-top: 3mm;
    display: flex; justify-content: space-between;
    font-size: 7.5pt; color: #8ea3b8; letter-spacing: 0.05em;
  }}
  .destacado {{ font-size: 12.5pt; line-height: 1.45; color: #12202f; }}
  .cita {{ border-left: 3px solid #0b93b5; padding-left: 5mm; color: #33506b;
           font-size: 11pt; }}
  .etiqueta {{ display: inline-block; background: #e6f6fb; color: #0b6f88;
               font-size: 8pt; font-weight: 700; padding: 1mm 2.5mm;
               border-radius: 10mm; margin-right: 2mm; }}
  .flujo {{ display: flex; gap: 3mm; margin-top: 4mm; }}
  .flujo .nodo {{ flex: 1; border: 1px solid #dbe4ee; border-radius: 2.5mm;
                  padding: 3mm 3.5mm; background: #f8fbfe; }}
  .flujo .nodo .paso {{ font-size: 7pt; letter-spacing: 0.12em; color: #0b93b5;
                        font-weight: 700; }}
  .flujo .nodo b {{ display: block; font-size: 10.5pt; margin: 0.6mm 0; }}
  .flujo .nodo span {{ font-size: 8pt; color: #6b8199; line-height: 1.3;
                       display: block; }}
  .errores {{ display: flex; gap: 6mm; margin-top: 3mm; align-items: flex-start; }}
  .errores figure {{ flex: 0 0 34mm; }}
  .errores img {{ width: 34mm; height: 34mm; object-fit: contain; border-radius: 2mm; }}
  .errores figcaption {{ font-size: 8pt; color: #4b6076; margin-top: 1.5mm; }}
  .errores figcaption .tenue {{ color: #8ea3b8; }}
  a {{ color: #0b7f9c; text-decoration: none; }}
</style>
</head>
<body>

<!-- 01 · portada -->
<section class="pagina portada">
  <p class="kicker">PIAD-428 · Inteligencia artificial con machine learning en Java</p>
  <h1>DIGIT<span class="acento">LAB</span></h1>
  <p class="entradilla">
    Reconocimiento de dígitos manuscritos con una red neuronal de tres capas
    implementada desde cero en Java, sin ninguna librería de machine learning.
  </p>

  <div class="cifras">
    <div class="cifra">
      <div class="valor">{pct(exactitud)} %</div>
      <div class="rotulo">exactitud en prueba</div>
    </div>
    <div class="cifra">
      <div class="valor">{decimal(f1_macro)}</div>
      <div class="rotulo">F1 macro</div>
    </div>
    <div class="cifra">
      <div class="valor">101 770</div>
      <div class="rotulo">parámetros</div>
    </div>
  </div>

  <div class="tira">
    <img src="assets/portada_digitos.png" alt="Seis dígitos de MNIST reconocidos por la red">
    <p class="pequeno" style="color:#7d93ad; margin-top:4mm">
      Seis muestras reales de MNIST · demo interactiva, sin instalación y sin conexión
    </p>
  </div>

  <div class="pie-portada">
    <span>Proyecto extra · SENATI 2026</span>
    <span>Informe técnico · 8 páginas</span>
  </div>
</section>

<!-- 02 · problema -->
<section class="pagina">
  <p class="kicker">01 · El problema</p>
  <h2>Que la máquina lea lo que escribimos</h2>
  <div class="linea-corta"></div>

  <p class="entradilla">
    Reconocer un dígito es trivial para una persona y difícil para una computadora:
    el mismo 7 puede ocupar cualquier posición, tamaño o inclinación. La red debe
    aprender la forma, no la posición.
  </p>

  <p>
    DigitLab resuelve una tarea clásica de visión artificial —clasificar las
    imágenes del dataset <strong>MNIST</strong>— pero con una restricción
    deliberada: <em>todo el algoritmo está escrito a mano</em>. No se usa
    TensorFlow, Weka, DL4J ni ninguna otra dependencia; solo la biblioteca
    estándar de Java 8.
  </p>

  <h3>Objetivos</h3>
  <ul class="pasos">
    <li><b>Comprender la matemática</b>Implementar propagación, softmax,
      entropía cruzada, retropropagación y descenso de gradiente sin cajas negras.</li>
    <li><b>Cerrar el ciclo completo</b>Cargar los datos, preprocesarlos, entrenar,
      evaluar con métricas honestas y publicar el modelo en una demo usable.</li>
    <li><b>Medir antes de presumir</b>Elegir la época con un conjunto de validación
      y reportar el resultado sobre un conjunto de prueba que nunca se tocó.</li>
  </ul>

  <div class="panel">
    <p class="pequeno tenue" style="margin-bottom:2mm">Por qué importa hacerlo a mano</p>
    <p class="destacado" style="margin:0">
      Una librería resuelve el problema en tres líneas. Escribirlo desde cero obliga
      a entender <strong>qué se deriva, qué se acumula y qué se actualiza</strong> en
      cada paso del entrenamiento.
    </p>
  </div>

  <div class="linea"></div>
  <div class="rejilla pequeno">
    <div>
      <h3>Alcance</h3>
      <p class="tenue" style="margin:0">Clasificación de diez clases (0–9) a partir de
      imágenes de 28 × 28 píxeles en escala de grises, con una red densa.</p>
    </div>
    <div>
      <h3>Fuera de alcance</h3>
      <p class="tenue" style="margin:0">Detección de dígitos en escenas, escritura
      continua, redes convolucionales y entrenamiento en el navegador.</p>
    </div>
  </div>

  <h3 style="margin-top:7mm">El recorrido del proyecto</h3>
  <div class="flujo">
    <div class="nodo">
      <div class="paso">01</div>
      <b>Datos</b>
      <span>MNIST en IDX, cargado con InputStream y GZIP.</span>
    </div>
    <div class="nodo">
      <div class="paso">02</div>
      <b>Red</b>
      <span>784 – 128 – 10 con ReLU, softmax y SGD.</span>
    </div>
    <div class="nodo">
      <div class="paso">03</div>
      <b>Métricas</b>
      <span>Matriz de confusión, precisión, recall y F1.</span>
    </div>
    <div class="nodo">
      <div class="paso">04</div>
      <b>Demo</b>
      <span>Pesos exportados y propagación en el navegador.</span>
    </div>
  </div>

  <div class="pie"><span>DIGITLAB · INFORME TÉCNICO</span><span>02 / 08</span></div>
</section>

<!-- 03 · datos -->
<section class="pagina">
  <p class="kicker">02 · Datos y preprocesado</p>
  <h2>Del píxel a la entrada de la red</h2>
  <div class="linea-corta"></div>

  <div class="rejilla">
    <div style="flex:1.35">
      <p>
        MNIST reúne <strong>70 000 imágenes</strong> de dígitos manuscritos, ya
        recortadas y centradas. Cada imagen es una matriz de 28 × 28 valores entre
        0 y 255, es decir, <strong>784 entradas</strong> por ejemplo.
      </p>
      <p>
        La partición es fija: 55 000 imágenes para entrenar, 5 000 para validar y
        10 000 para probar. La validación decide qué época se guarda; la prueba se
        usa una sola vez, al final.
      </p>

      <h3>Normalización del trazo</h3>
      <ol class="pasos">
        <li><b>Recortar</b>Se elimina el fondo y se ajusta la caja del trazo.</li>
        <li><b>Escalar</b>El lado mayor baja a 20 px sin deformar el dígito.</li>
        <li><b>Centrar</b>El centro de masa queda en el centro del lienzo de 28 × 28.</li>
        <li><b>Normalizar</b>Los 784 valores quedan entre 0 y 1.</li>
      </ol>
      <p class="pequeno tenue" style="margin:0">
        El mismo preprocesado se aplica al dibujo del usuario en la web, para que la
        entrada sea siempre del mismo tipo que la del entrenamiento.
      </p>
    </div>
    <div style="flex:0.85">
      <figure>
        <img src="assets/digito_28.png" alt="Imagen de 28 por 28 píxeles ampliada con su rejilla">
        <figcaption>Una imagen de MNIST ampliada: 28 × 28 = 784 entradas.</figcaption>
      </figure>
    </div>
  </div>

  <div style="margin-top:9mm">
    <h3>Reparto del dataset</h3>
    <div style="display:flex; gap:0; margin:3mm 0 2mm; border-radius:2mm; overflow:hidden">
      <div style="width:55%; background:#0b93b5; height:8mm"></div>
      <div style="width:5%; background:#f0a93c; height:8mm"></div>
      <div style="width:10%; background:#7b6cf6; height:8mm"></div>
      <div style="width:30%; background:#e8eef5; height:8mm"></div>
    </div>
    <div class="rejilla pequeno">
      <div><span class="etiqueta">55 000</span> entrenamiento</div>
      <div><span class="etiqueta">5 000</span> validación</div>
      <div><span class="etiqueta">10 000</span> prueba</div>
    </div>
  </div>

  <div class="panel" style="margin-top:7mm">
    <h3 style="margin-bottom:2mm">¿Por qué centrar por el centro de masa?</h3>
    <p class="pequeno tenue" style="margin:0">
      Un mismo 7 puede dibujarse en cualquier esquina del lienzo. Si se centra por el
      promedio de la tinta, la red no gasta capacidad aprendiendo posición: aprende
      forma. Es el mismo criterio que ya trae MNIST, y por eso el dibujo del usuario
      se normaliza igual antes de predecir.
    </p>
  </div>

  <div class="linea"></div>
  <p class="cita" style="margin:0">
    Si el conjunto de prueba participa en cualquier decisión, deja de ser una prueba.
    Por eso la mejor época se elige solo con validación.
  </p>

  <div class="pie"><span>DIGITLAB · INFORME TÉCNICO</span><span>03 / 08</span></div>
</section>

<!-- 04 · modelo -->
<section class="pagina">
  <p class="kicker">03 · El modelo</p>
  <h2>Tres capas, 101 770 parámetros</h2>
  <div class="linea-corta"></div>

  <div class="diagrama">
    <div class="capa">
      <div class="rotulo">Entrada</div>
      <div class="n">784</div>
      <div class="detalle">28 × 28 píxeles</div>
    </div>
    <div class="flecha">→</div>
    <div class="capa">
      <div class="rotulo">Oculta</div>
      <div class="n" style="color:#7b6cf6">128</div>
      <div class="detalle">ReLU · 100 352 pesos</div>
    </div>
    <div class="flecha">→</div>
    <div class="capa">
      <div class="rotulo">Salida</div>
      <div class="n" style="color:#e09a2b">10</div>
      <div class="detalle">softmax · 1 280 pesos</div>
    </div>
  </div>

  <p>
    El total es <strong>101 770 parámetros</strong>: 100 352 pesos y 128 sesgos en la
    capa oculta, más 1 280 pesos y 10 sesgos en la salida. Es un modelo pequeño:
    cabe en 400 kB y se entrena en menos de un minuto en CPU.
  </p>

  <h3>Propagación hacia adelante</h3>
  <div class="formula">
    h = ReLU(x · W₁ + b₁)<br>
    z = h · W₂ + b₂<br>
    p = softmax(z) = e<sup>zᵢ</sup> / Σ e<sup>zⱼ</sup>
    <span class="nota">ReLU(z) = max(0, z). Softmax convierte las diez salidas en
    probabilidades que suman 1.</span>
  </div>

  <h3>Función de pérdida</h3>
  <div class="formula">
    L = −log p<sub>y</sub> + (λ / 2) · Σ w²
    <span class="nota">Entropía cruzada sobre la clase correcta y, además,
    regularización L2 con λ = 1 × 10⁻⁴.</span>
  </div>

  <h3>Retropropagación</h3>
  <div class="formula">
    δ₂ = p − y<br>
    δ₁ = (δ₂ · W₂ᵀ) ⊙ 1[h &gt; 0]<br>
    ∂L/∂W = hᵀ · δ + λ · W
    <span class="nota">La derivada de softmax con entropía cruzada se simplifica a
    p − y: la probabilidad menos el vector one-hot de la etiqueta.</span>
  </div>

  <p class="pequeno tenue" style="margin:0">
    La implementación no usa álgebra matricial externa: cada producto y cada suma se
    escribe con bucles explícitos en <code>RedNeuronal.java</code>.
  </p>

  <div class="panel" style="margin-top:7mm">
    <h3 style="margin-bottom:2.5mm">Qué hace cada capa</h3>
    <div class="rejilla pequeno">
      <div>
        <strong>128 neuronas ocultas</strong><br>
        Combinan píxeles y detectan trazos: bordes, curvas, cruces. La ReLU deja pasar
        solo la evidencia positiva.
      </div>
      <div>
        <strong>10 neuronas de salida</strong><br>
        Cada una acumula evidencia a favor de un dígito; softmax normaliza esas diez
        puntuaciones en probabilidades.
      </div>
      <div>
        <strong>Un modelo pequeño</strong><br>
        101 770 parámetros ocupan unos 400 kB. Entrenar diez épocas cabe en CPU y en
        menos de un minuto.
      </div>
    </div>
  </div>

  <div class="pie"><span>DIGITLAB · INFORME TÉCNICO</span><span>04 / 08</span></div>
</section>

<!-- 05 · entrenamiento -->
<section class="pagina">
  <p class="kicker">04 · Entrenamiento</p>
  <h2>Diez épocas, {segundos_totales:.0f} segundos</h2>
  <div class="linea-corta"></div>

  <div class="rejilla">
    <div>
      <table>
        <tr><th>Hiperparámetro</th><th style="text-align:right">Valor</th></tr>
        <tr><td>Épocas</td><td class="num">10</td></tr>
        <tr><td>Mini-lote</td><td class="num">32</td></tr>
        <tr><td>Tasa de aprendizaje</td><td class="num">0,05 · ×0,92 por época</td></tr>
        <tr><td>Momento</td><td class="num">0,9</td></tr>
        <tr><td>Regularización L2</td><td class="num">1 × 10⁻⁴</td></tr>
        <tr><td>Inicialización</td><td class="num">He · semilla 428</td></tr>
        <tr><td>Mejor época</td><td class="num">{epoca_mejor} · {pct(mejor_val)} %</td></tr>
      </table>
      <p class="pequeno tenue" style="margin-top:3mm">
        Semilla fija y orden de barajado reproducible: la misma corrida produce las
        mismas cifras.
      </p>
    </div>
    <div style="flex:0.95">
      <pre><span class="c">// nucleo del entrenamiento</span>
<span class="k">for</span> (int ep = 0; ep &lt; epocas; ep++) {{
    barajar(orden, rnd);
    <span class="k">for</span> (cada lote de 32) {{
        adelante(x);
        acumularGradientes(y);
        actualizar(lr, 1e-4f, 0.9f);
    }}
    lr *= 0.92f;
    evaluarValidacion(red);
}}</pre>
      <p class="pequeno tenue" style="margin-top:3mm">
        Se guarda la época con mejor exactitud de validación, no la última.
      </p>
    </div>
  </div>

  <div style="margin-top:6mm">
    <figure>
      <img src="assets/curvas.png" alt="Curvas de pérdida y exactitud por época">
      <figcaption>Pérdida de entrenamiento y exactitud de entrenamiento y validación
      en las diez épocas.</figcaption>
    </figure>
  </div>

  <div class="linea"></div>
  <table>
    <tr><th>Época</th><th>Pérdida</th><th>Entrenamiento</th><th>Validación</th><th>Tiempo</th></tr>
    {filas_epoca}
  </table>

  <div class="pie"><span>DIGITLAB · INFORME TÉCNICO</span><span>05 / 08</span></div>
</section>

<!-- 06 · resultados -->
<section class="pagina">
  <p class="kicker">05 · Resultados</p>
  <h2>98 de cada 100 dígitos, bien</h2>
  <div class="linea-corta"></div>

  <div class="rejilla" style="align-items:flex-start">
    <div style="flex:0.78">
      <div style="font-size:44pt; font-weight:700; color:#0b7f9c; line-height:1">
        {pct(exactitud)} %
      </div>
      <p class="tenue pequeno" style="margin:2mm 0 5mm">
        exactitud sobre {entero(total)} imágenes no vistas:
        {entero(aciertos)} aciertos y {entero(total - aciertos)} errores.
      </p>
      <table>
        <tr><th>Métrica</th><th style="text-align:right">Valor</th></tr>
        <tr><td>Exactitud</td><td class="num">{pct(exactitud)} %</td></tr>
        <tr><td>F1 macro</td><td class="num">{decimal(f1_macro)}</td></tr>
        <tr><td>Tasa de error</td><td class="num">{pct(error)} %</td></tr>
        <tr><td>Mejor validación</td><td class="num">{pct(mejor_val)} %</td></tr>
      </table>
      <p class="pequeno tenue" style="margin-top:3mm">
        Un F1 macro parejo indica que ninguna clase sostiene sola el resultado.
      </p>
    </div>
    <div style="flex:1.22">
      <figure>
        <img src="assets/matriz_informe.png" alt="Matriz de confusión de las diez clases">
        <figcaption>Matriz de confusión: filas reales, columnas predichas. La diagonal
        reúne los 9 803 aciertos.</figcaption>
      </figure>
    </div>
  </div>

  <div class="linea"></div>
  <div class="rejilla">
    <div>
      <h3>Métricas por clase</h3>
      <table>
        <tr><th>D</th><th>Precisión</th><th>Recall</th><th>F1</th></tr>
        {filas_clase}
      </table>
    </div>
    <div>
      <h3>Confusiones más frecuentes</h3>
      <table>
        <tr><th>Par</th><th style="text-align:right">Casos</th><th>Peso</th></tr>
        {filas_confusion}
      </table>
      <p class="pequeno tenue" style="margin-top:3mm">
        Los errores se concentran en formas parecidas. La red no entiende el número:
        aprende patrones de píxeles.
      </p>
    </div>
  </div>

  <p class="pequeno tenue" style="margin-top:3mm">
    La clase más difícil es el <strong>{peor_clase[0]}</strong>
    (F1 {pct(peor_clase[3])} %), que se confunde con 9 cuando el trazo queda cerrado.
    Aun así, ninguna clase baja del 97 %.
  </p>

  <div class="pie"><span>DIGITLAB · INFORME TÉCNICO</span><span>06 / 08</span></div>
</section>

<!-- 07 · demo -->
<section class="pagina">
  <p class="kicker">06 · Producto</p>
  <h2>El modelo en el navegador</h2>
  <div class="linea-corta"></div>

  <p>
    La demo permite dibujar un dígito y ver, en vivo, cómo la red reparte sus
    probabilidades entre las diez clases. La inferencia ocurre por completo en el
    navegador: no hay servidor ni llamadas a la red.
  </p>

  <div class="rejilla" style="align-items:flex-start; margin-top:5mm">
    <div style="flex:1.15">
      <figure>
        <img src="assets/demo_web.png" alt="Captura de la demo web de DigitLab">
        <figcaption>Un 7 dibujado a mano: el modelo le asigna el 100 % de la
        probabilidad.</figcaption>
      </figure>
    </div>
    <div style="flex:0.85">
      <h3>Cómo viaja el modelo</h3>
      <ol class="pasos">
        <li><b>Java entrena</b>El motor calcula pesos y métricas, y guarda
          <code>modelo.bin</code>.</li>
        <li><b>Java exporta</b><code>Exportador.java</code> serializa los pesos como
          float32 en base64 dentro de <code>modelo.js</code>.</li>
        <li><b>JavaScript infiere</b>La página decodifica los arreglos y repite la
          propagación hacia adelante.</li>
      </ol>
      <p class="pequeno tenue" style="margin:0">
        Mismo modelo, otro lenguaje. El entrenamiento nunca ocurre en el navegador.
      </p>
    </div>
  </div>

  <div class="panel" style="margin-top:6mm">
    <h3 style="margin-bottom:2mm">Qué muestra la interfaz</h3>
    <div class="rejilla pequeno">
      <div>Probabilidad de cada dígito, no solo la respuesta ganadora.</div>
      <div>La entrada exacta de 28 × 28 que recibe la red, ya normalizada.</div>
      <div>Curvas de entrenamiento, matriz de confusión y muestras de prueba.</div>
    </div>
  </div>

  <p class="pequeno tenue" style="margin-top:5mm">
    Archivos: <code>web/index.html</code>, <code>web/estilos.css</code>,
    <code>web/app.js</code> y <code>web/modelo.js</code>. Se abre con doble clic y
    funciona sin conexión.
  </p>

  <h3 style="margin-top:6mm">Tres errores reales del conjunto de prueba</h3>
  <div class="errores">
    {galeria}
  </div>
  <p class="pequeno tenue" style="margin-top:3mm">
    Seleccionarlas en la galería de la demo reproduce la predicción equivocada.
  </p>

  <div class="pie"><span>DIGITLAB · INFORME TÉCNICO</span><span>07 / 08</span></div>
</section>

<!-- 08 · cierre -->
<section class="pagina">
  <p class="kicker">07 · Conclusiones</p>
  <h2>Lo que deja el proyecto</h2>
  <div class="linea-corta"></div>

  <ul class="pasos">
    <li><b>La matemática visible</b>Propagación, gradientes y softmax implementados
      paso a paso permiten explicar cada número que aparece en pantalla.</li>
    <li><b>El ciclo completo</b>Datos, preprocesado, entrenamiento, métricas y una demo
      que cualquiera puede usar sin instalar nada.</li>
    <li><b>Medir antes de presumir</b>Validación para decidir, prueba para reportar y
      errores analizados en lugar de escondidos.</li>
  </ul>

  <div class="linea"></div>
  <div class="rejilla">
    <div>
      <h3>Trabajo futuro</h3>
      <p class="pequeno tenue">
        Una red convolucional simple, aumento de datos con rotaciones y traslaciones
        pequeñas, y calibración de probabilidades para detectar dígitos ambiguos.
      </p>
    </div>
    <div>
      <h3>Reproducibilidad</h3>
      <p class="pequeno tenue">
        Semilla 428, hiperparámetros fijos y datos públicos. El repositorio incluye el
        JAR compilado y el modelo entrenado; el entrenamiento completo tarda alrededor
        de un minuto en CPU.
      </p>
    </div>
  </div>

  <div class="panel-oscuro" style="margin-top:7mm">
    <p class="pequeno" style="color:#8ba2bf; letter-spacing:0.12em; margin-bottom:3mm">
      RECURSOS
    </p>
    <p style="margin:0 0 2mm">
      <span style="color:#4de3ff">Repositorio</span><br>
      github.com/sebastianespinozaca-lgtm/digitlab-piad428
    </p>
    <p style="margin:0">
      <span style="color:#4de3ff">Demo</span><br>
      sebastianespinozaca-lgtm.github.io/digitlab-piad428/web/
    </p>
  </div>

  <h3 style="margin-top:7mm">Referencias</h3>
  <p class="pequeno tenue" style="line-height:1.5">
    LeCun, Y., Cortés, C. y Burges, C. (1998). <em>The MNIST database of handwritten
    digits</em>. <a href="http://yann.lecun.com/exdb/mnist/">yann.lecun.com/exdb/mnist</a><br>
    He, K. et al. (2015). Delving deep into rectifiers: surpassing human-level
    performance on ImageNet classification.<br>
    Goodfellow, I., Bengio, Y. y Courville, A. (2016). <em>Deep Learning</em>. MIT Press.
  </p>

  <div class="pie"><span>DIGITLAB · INFORME TÉCNICO</span><span>08 / 08</span></div>
</section>

</body>
</html>
"""

SALIDA.write_text(HTML, encoding="utf-8")
print("Guardado:", SALIDA)
print("exactitud", exactitud, "f1", f1_macro, "mejor val", mejor_val,
      "segundos", round(segundos_totales, 1))
print("confusiones:", confusiones[:4])
