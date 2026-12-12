# DigitLab · Guion del video

**Proyecto extra · PIAD-428 — Inteligencia Artificial con Machine Learning en Java**
Duración objetivo: **5 min 45 s** (versión corta: 3 min, usando solo los bloques ★).

---

## Antes de grabar

- Resolución 1920 × 1080, 30 fps. Navegador al 100 % de zoom y sin marcadores.
- Cerrar notificaciones, correo y pestañas que no se usen.
- Tener abierta la página `web/index.html` y una pestaña con el repositorio.
- Probar el dibujo con mouse o tableta gráfica. Si el trazo sale tembloroso, usar
  la galería de muestras como plan B.
- Grabar la voz y la pantalla en la misma toma si es posible; si no, grabar
  primero la narración y después sincronizar las acciones.
- Nombre sugerido del archivo: `PIAD-428_DigitLab_Video.mp4`.

---

## Estructura y tiempos

| Tiempo | Bloque | En pantalla |
|---|---|---|
| 0:00 – 0:20 | Gancho | Portada del video / demo con un dígito ya dibujado |
| 0:20 – 0:50 | El problema | Diapositiva 2 |
| 0:50 – 1:30 | Datos y preprocesado | Diapositiva 3 |
| 1:30 – 2:20 | Arquitectura | Diapositiva 4 |
| 2:20 – 3:15 | Entrenamiento y código | Diapositiva 5 + `RedNeuronal.java` |
| 3:15 – 4:05 | Resultados | Diapositiva 6 + sección Resultados de la web |
| 4:05 – 5:20 | Demo en vivo | Página principal |
| 5:20 – 5:45 | Cierre | Diapositiva 8 / repositorio |

---

## Guion literal

### 0:00 – 0:20 · Gancho

**En pantalla:** la demo con un **7** ya dibujado y la predicción al 99 %.

> ¿Cómo ve una computadora un número escrito a mano? Para nosotros es un 7.
> Para una máquina, al principio, solo son 784 píxeles grises. En este proyecto
> le enseñé a una red neuronal, escrita desde cero en Java, a leerlos.

**Acción:** limpiar el lienzo y dejar la página lista para la demo.

### 0:20 – 0:50 · El problema ★

**En pantalla:** diapositiva 2.

> DigitLab resuelve una tarea clásica de visión artificial: clasificar dígitos
> manuscritos del dataset MNIST. El reto no es solo acertar. El reto es
> construir el ciclo completo de machine learning en Java —cargar los datos,
> preprocesarlos, entrenar, evaluar y llevar el modelo a una demo interactiva—
> sin TensorFlow, sin Weka y sin ninguna librería de machine learning.

### 0:50 – 1:30 · Datos y preprocesado ★

**En pantalla:** diapositiva 3; si se quiere, un zoom a una imagen de 28 × 28.

> MNIST tiene 70 000 imágenes de 28 por 28 píxeles en escala de grises. Usé
> 55 000 para entrenar, 5 000 para validar y 10 000 para probar. La validación
> sirve para elegir la mejor época; la prueba se toca una sola vez, al final.
>
> Antes de entrar a la red, cada imagen se normaliza: se recorta el dígito, se
> escala a 20 por 20 conservando la proporción y se centra por su centro de
> masa en un lienzo de 28 por 28. Así la red no aprende posición, aprende forma.

### 1:30 – 2:20 · Arquitectura ★

**En pantalla:** diapositiva 4, con el diagrama 784 → 128 → 10.

> La red tiene tres capas: 784 entradas, 128 neuronas ocultas con activación
> ReLU y 10 salidas, una por cada dígito. En total son 101 770 parámetros.
>
> La capa de salida usa softmax, que convierte las diez salidas en
> probabilidades que suman uno. La pérdida es entropía cruzada: castiga más
> cuando la respuesta correcta recibe poca probabilidad. El aprendizaje es
> retropropagación con descenso de gradiente por mini-lotes.

### 2:20 – 3:15 · Entrenamiento y código

**En pantalla:** diapositiva 5 y, durante 15 segundos, `RedNeuronal.java` con
las funciones `adelante`, `acumularGradientes` y `actualizar`.

> Todo el entrenamiento está en `RedNeuronal.java`. Cada época baraja las
> 55 000 imágenes, las procesa en lotes de 32, acumula los gradientes y
> actualiza los pesos con momento 0,9 y regularización L2.
>
> La tasa de aprendizaje empieza en 0,05 y baja un 8 % por época. Diez épocas
> tardan alrededor de 50 segundos en CPU, sin GPU. Al terminar se guarda la
> época con mejor exactitud de validación, no la última. Ese detalle evita
> quedarnos con un modelo que ya empezó a memorizar.

### 3:15 – 4:05 · Resultados ★

**En pantalla:** diapositiva 6 y luego la matriz de confusión de la web.

> En las 10 000 imágenes de prueba el modelo acierta el 98,03 %: 9 803 dígitos
> correctos y 197 errores. El F1 macro es 0,9802, así que no hay una clase que
> cargue con todo el resultado.
>
> La matriz de confusión muestra dónde falla. Los errores más frecuentes son
> 4 con 9 y 9 con 4: un 4 mal cerrado se parece a un 9. También aparecen 3 con
> 5 y 6 con 4. Son confusiones de forma, no de significado. La red no
> “entiende” el número: aprende patrones de píxeles.

### 4:05 – 5:20 · Demo en vivo ★

**En pantalla:** página principal, panel del lienzo y panel de salida.

> Y esto es lo que ve el usuario. Dibujo un 3.

**Acción:** dibujar un 3 con un solo trazo, sin prisa. Esperar a que aparezca
la predicción.

> La red reparte las probabilidades y el 3 gana con más del 99 %. Las barras
> muestran la probabilidad de cada dígito, no solo la respuesta.
>
> Borro y pruebo con un 7.

**Acción:** pulsar **Limpiar**, dibujar un 7 y esperar.

> Aquí abajo está la entrada exacta de 28 por 28 que recibe la red: el trazo
> recortado y centrado. Y si el dígito es ambiguo, aparece la segunda opción.
>
> La inferencia ocurre en el navegador, pero los pesos vienen del entrenamiento
> en Java. El archivo `modelo.js` los guarda como números de 32 bits en base64;
> el navegador solo repite la multiplicación de matrices.

**Acción:** bajar a **Muestras de prueba** y hacer clic en la muestra
`4 → 9`, marcada en rojo.

> Esta muestra es un 4 que el modelo confundió con 9. No es magia: es un patrón
> de píxeles parecido al de un 9. Y estos son los errores que la matriz de
> confusión resume.

### 5:20 – 5:45 · Cierre

**En pantalla:** diapositiva 8, con el repositorio y la URL de la demo.

> DigitLab me permitió entender la matemática que hay detrás de una red
> neuronal y cerrar el ciclo completo: datos, modelo, métricas y producto.
> Como siguiente paso probaría una red convolucional o aumento de datos para
> bajar el error.
>
> El código, la presentación y la demo están en el repositorio. Gracias.

---

## Versión corta (3 minutos)

Si el profesor limita el tiempo, usar solo los bloques marcados con ★ y reducir
la demo a dos dibujos:

1. Gancho (15 s).
2. Problema y datos (40 s): “clasificar dígitos de MNIST, 55 000 / 5 000 / 10 000,
   preprocesado de 20 × 20 centrado”.
3. Arquitectura (30 s): 784 – 128 – 10, ReLU, softmax, 101 770 parámetros.
4. Resultados (30 s): 98,03 %, F1 0,9802, 4 ↔ 9.
5. Demo (50 s): un 3, un 7 y una muestra fallida.
6. Cierre (15 s).

---

## Preguntas probables del profesor

**¿Por qué 128 neuronas ocultas?**
Es un punto medio: con 64 baja la exactitud; con 256 la mejora es marginal y el
entrenamiento se vuelve más lento. 128 da 98 % en menos de un minuto en CPU.

**¿Por qué no usaste una red convolucional?**
El objetivo del curso era implementar el algoritmo a mano. Una CNN requiere
convoluciones y pooling que habrían alejado el foco de la retropropagación.
Queda como trabajo futuro.

**¿98 % no es sospechosamente alto?**
MNIST es un dataset limpio y centrado; un perceptrón multicapa bien entrenado
ronda el 98 %. No usé las imágenes de prueba para ajustar nada: la mejor época
se eligió con validación.

**¿Cómo evitas overfitting?**
Con regularización L2, una tasa de aprendizaje que decae, una época de
validación independiente y guardando la mejor época, no la última.

**¿La web entrena el modelo?**
No. La web solo hace inferencia con los pesos exportados desde Java. El
entrenamiento y las métricas se generan en el motor Java.

**¿Qué mejorarías?**
Aumento de datos (rotaciones y traslaciones pequeñas), una CNN simple y
calibración de probabilidades para detectar dígitos ambiguos.

---

## Checklist final

- [ ] Se entiende la voz y no hay ruido de fondo.
- [ ] El cursor no tapa el dígito mientras se dibuja.
- [ ] La predicción se espera hasta que termina la animación.
- [ ] Se muestra la matriz de confusión y al menos una muestra fallida.
- [ ] Se menciona que el modelo se entrenó en Java y que la demo es local.
- [ ] El video dura entre 5 y 6 minutos (o 3 en la versión corta).
- [ ] Se ve el repositorio o la URL de la demo al cierre.
