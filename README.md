# DigitLab

**Reconocimiento de dígitos manuscritos con una red neuronal implementada en Java, sin librerías de machine learning.**

Proyecto del curso **PIAD-428 · Inteligencia Artificial con Machine Learning en Java (Oracle)** — SENATI, 2026.

![Exactitud 98,03 %](https://img.shields.io/badge/exactitud-98%2C03%20%25-2ec4d6)
![F1 macro 0,9802](https://img.shields.io/badge/F1%20macro-0%2C9802-2ec4d6)
![Java 8](https://img.shields.io/badge/Java-8-orange)

## Qué es

DigitLab entrena un perceptrón multicapa de **784 – 128 – 10** para reconocer
los dígitos del dataset **MNIST**. Todo el aprendizaje —propagación, softmax,
entropía cruzada, retropropagación, descenso de gradiente y momento— está
escrito a mano en Java. No se usa TensorFlow, Weka, DL4J ni ninguna otra
dependencia.

La página web permite **dibujar un dígito** y ver, en vivo, cómo la red reparte
sus probabilidades entre las diez clases. La inferencia del navegador usa los
pesos exportados por el motor Java: el modelo es el mismo, solo cambia el
lenguaje que ejecuta la multiplicación de matrices.

## Resultados

| Métrica | Valor |
|---|---|
| Exactitud en prueba (10 000 imágenes no vistas) | **98,03 %** |
| F1 macro | **0,9802** |
| Mejor exactitud de validación (5 000 imágenes) | 98,26 % |
| Arquitectura | 784 – 128 – 10 |
| Parámetros | 101 770 |
| Entrenamiento | 10 épocas · ~50 s en CPU |
| Aciertos / errores | 9 803 / 197 |

La matriz de confusión completa, las curvas de entrenamiento y el análisis de
errores están en la página web, sección **Resultados**. El informe técnico de
`docs/DigitLab_Informe.pdf` desarrolla la misma información con las fórmulas y
las métricas por clase.

## Abrir la demo

Doble clic en `web/index.html`. Funciona sin servidor ni conexión: los pesos
están en `web/modelo.js` y el dibujo se procesa en el navegador.

> También se puede servir la carpeta con `py -m http.server 8000` y abrir
> <http://localhost:8000/web/>.

## Entrenar desde cero

Requisitos: **Java 8 o superior**. El repositorio incluye `java/digitlab.jar`
ya compilado y el modelo entrenado en `java/modelo/modelo.bin`.

1. Descargar MNIST (una sola vez):

   ```
   java\descargar_datos.bat
   ```

   Descarga los cuatro archivos IDX en `java/datos/`.

2. Entrenar y exportar el modelo a la web:

   ```
   java\entrenar.bat
   ```

   Equivale a:

   ```
   cd java
   java -jar digitlab.jar --entrenar --epocas 10 --exportar ..\web
   ```

3. Evaluar el modelo guardado:

   ```
   java\evaluar.bat
   ```

   Vuelve a calcular métricas sobre las 10 000 imágenes de prueba, así que
   también necesita los archivos de MNIST en `java/datos/`.

### Opciones del motor

```
--entrenar              entrena la red y guarda el modelo
--evaluar               evalúa el modelo guardado
--exportar <carpeta>    exporta modelo.js con pesos y métricas
--datos <carpeta>       carpeta con los archivos IDX (defecto: datos)
--epocas <n>            épocas (defecto: 10)
--ocultas <n>           neuronas ocultas (defecto: 128)
--lote <n>              mini-lote (defecto: 32)
--lr <f>                tasa de aprendizaje (defecto: 0.05)
--limite <n>            máximo de imágenes de entrenamiento
--prueba <n>            máximo de imágenes de prueba
--validacion <n>        imágenes apartadas para validación (defecto: 5000)
```

## Cómo funciona

### Datos

- 70 000 imágenes de 28 × 28 píxeles, en escala de grises.
- 55 000 para entrenamiento, 5 000 para validación y 10 000 para prueba.
- La validación elige la mejor época; la prueba se usa una sola vez, al final.
- Cada trazo se recorta, se escala a 20 × 20 conservando la proporción y se
  centra por su centro de masa en un lienzo de 28 × 28, igual que MNIST.

### Red

```
entrada 784  →  oculta 128 (ReLU)  →  salida 10 (softmax)
```

- Pesos inicializados con He y semilla fija (428).
- Pérdida: entropía cruzada.
- Optimización: SGD por mini-lotes de 32, momento 0,9 y regularización L2 de
  1 × 10⁻⁴.
- Tasa de aprendizaje 0,05 con decaimiento de 0,92 por época.

### Exportación a la web

`Exportador.java` serializa los pesos como `float32` en base64 dentro de
`modelo.js`, junto con el historial, la matriz de confusión y 26 muestras de
prueba. `web/app.js` decodifica esos arreglos y repite la propagación hacia
adelante en JavaScript. No hay llamadas al servidor ni inferencia remota.

## Estructura

```
java/
  src/pe/senati/digitlab/
    Main.java          línea de comandos y orquestación
    Mnist.java         lectura de los archivos IDX comprimidos
    RedNeuronal.java   capas, softmax, retropropagación y SGD
    Metricas.java      matriz de confusión, precisión, recall y F1
    Modelo.java        guardado/carga del modelo e historial
    Exportador.java    modelo.js para la página web
  modelo/              modelo.bin e historial.csv
  digitlab.jar         motor compilado para Java 8
  compilar.bat         recompila el JAR
  entrenar.bat         entrena y exporta a la web
  evaluar.bat          evalúa el modelo guardado
  descargar_datos.bat  descarga MNIST
web/
  index.html           demo interactiva
  estilos.css          identidad visual
  app.js               preprocesado, inferencia y gráficas
  modelo.js            pesos y métricas exportados por Java
docs/
  guion-video.md       guion de la presentación en video
  DigitLab_Presentacion.pptx / .pdf
  DigitLab_Informe.pdf informe técnico de 8 páginas
```

## Recompilar

Con un JDK 8+ en el `PATH`:

```
java\compilar.bat
```

o manualmente:

```
javac -encoding UTF-8 -source 1.8 -target 1.8 -d out @fuentes.txt
jar cfe digitlab.jar pe.senati.digitlab.Main -C out .
```

## Reproducibilidad

La semilla es fija (`428`) y el orden de las épocas también, así que una
corrida completa con los mismos hiperparámetros produce las mismas cifras.
El entrenamiento completo tarda alrededor de 50 segundos en un procesador
moderno; no requiere GPU.

## Datos y créditos

- Dataset: **MNIST** — Y. LeCun, L. Cortés y C. Burges (1998).
  <http://yann.lecun.com/exdb/mnist/>
- Curso: PIAD-428 · Artificial Intelligence with Machine Learning in Java.
- Proyecto académico, SENATI 2026.
