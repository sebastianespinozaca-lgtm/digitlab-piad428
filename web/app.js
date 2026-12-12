/* DigitLab · interfaz y propagación en el navegador.
   Los pesos vienen de modelo.js, exportados por el motor Java. */
(function () {
  "use strict";

  var M = window.DIGITLAB;
  if (!M) {
    return;
  }

  var ENTRADA = 784;
  var OCULTAS = M.arquitectura[1];
  var SALIDA = M.arquitectura[2];
  var LADO = 28;

  if (M.arquitectura[0] !== ENTRADA) {
    ENTRADA = M.arquitectura[0];
  }

  /* ------------------------------------------------------------ modelo */

  function base64AFlotantes(b64) {
    var bin = atob(b64);
    var bytes = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) {
      bytes[i] = bin.charCodeAt(i);
    }
    return new Float32Array(bytes.buffer);
  }

  function base64ABytes(b64) {
    var bin = atob(b64);
    var bytes = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) {
      bytes[i] = bin.charCodeAt(i);
    }
    return bytes;
  }

  var W1 = base64AFlotantes(M.pesos.w1);
  var B1 = base64AFlotantes(M.pesos.b1);
  var W2 = base64AFlotantes(M.pesos.w2);
  var B2 = base64AFlotantes(M.pesos.b2);

  var pre = new Float32Array(OCULTAS);
  var act = new Float32Array(OCULTAS);
  var logits = new Float32Array(SALIDA);
  var probs = new Float32Array(SALIDA);
  var entrada = new Float32Array(ENTRADA);

  function propagar(x) {
    var h, i, o;
    for (h = 0; h < OCULTAS; h++) {
      var suma = B1[h];
      var base = h * ENTRADA;
      for (i = 0; i < ENTRADA; i++) {
        suma += W1[base + i] * x[i];
      }
      pre[h] = suma;
      act[h] = suma > 0 ? suma : 0;
    }
    var max = -Infinity;
    for (o = 0; o < SALIDA; o++) {
      var s = B2[o];
      var b = o * OCULTAS;
      for (h = 0; h < OCULTAS; h++) {
        s += W2[b + h] * act[h];
      }
      logits[o] = s;
      if (s > max) {
        max = s;
      }
    }
    var total = 0;
    for (o = 0; o < SALIDA; o++) {
      var e = Math.exp(logits[o] - max);
      probs[o] = e;
      total += e;
    }
    for (o = 0; o < SALIDA; o++) {
      probs[o] /= total;
    }
    return probs;
  }

  /* ------------------------------------------------------------ formato */

  function pct(valor, decimales) {
    var d = decimales === undefined ? 2 : decimales;
    return (valor * 100).toFixed(d).replace(".", ",") + " %";
  }

  function decimal(valor, decimales) {
    return valor.toFixed(decimales).replace(".", ",");
  }

  function miles(n) {
    return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  }

  /* ------------------------------------------------------------ lienzo */

  var lienzo = document.getElementById("lienzo");
  var ctx = lienzo.getContext("2d", { willReadFrequently: true });
  var guia = document.getElementById("guia");

  var temp = document.createElement("canvas");
  var tctx = temp.getContext("2d", { willReadFrequently: true });
  var mini = document.createElement("canvas");
  mini.width = LADO;
  mini.height = LADO;
  var mctx = mini.getContext("2d", { willReadFrequently: true });

  var vista = document.getElementById("vista");
  var vctx = vista.getContext("2d");

  var dibujando = false;
  var ultimo = null;
  var modoEjemplo = false;
  var pixelesEjemplo = null;
  var pendiente = false;

  function coordenada(e) {
    var r = lienzo.getBoundingClientRect();
    return {
      x: (e.clientX - r.left) * (lienzo.width / r.width),
      y: (e.clientY - r.top) * (lienzo.height / r.height)
    };
  }

  function pincel() {
    ctx.lineWidth = 20;
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.strokeStyle = "#ffffff";
    ctx.fillStyle = "#ffffff";
  }

  function punto(p) {
    ctx.beginPath();
    ctx.arc(p.x, p.y, 10, 0, Math.PI * 2);
    ctx.fill();
  }

  function ocultarGuia() {
    if (guia) {
      guia.classList.add("oculto");
    }
  }

  function mostrarGuia() {
    if (guia) {
      guia.classList.remove("oculto");
    }
  }

  function programar() {
    if (pendiente) {
      return;
    }
    pendiente = true;
    requestAnimationFrame(function () {
      pendiente = false;
      if (dibujando) {
        actualizar();
      }
    });
  }

  lienzo.addEventListener("pointerdown", function (e) {
    if (e.button !== undefined && e.button !== 0) {
      return;
    }
    e.preventDefault();
    modoEjemplo = false;
    pixelesEjemplo = null;
    dibujando = true;
    if (lienzo.setPointerCapture) {
      try {
        lienzo.setPointerCapture(e.pointerId);
      } catch (err) {
        /* eventos sintéticos no tienen puntero activo */
      }
    }
    pincel();
    ultimo = coordenada(e);
    punto(ultimo);
    ocultarGuia();
    programar();
  });

  lienzo.addEventListener("pointermove", function (e) {
    if (!dibujando) {
      return;
    }
    e.preventDefault();
    var p = coordenada(e);
    pincel();
    ctx.beginPath();
    ctx.moveTo(ultimo.x, ultimo.y);
    ctx.lineTo(p.x, p.y);
    ctx.stroke();
    ultimo = p;
    programar();
  });

  function terminarTrazo() {
    if (!dibujando) {
      return;
    }
    dibujando = false;
    actualizar();
  }

  lienzo.addEventListener("pointerup", terminarTrazo);
  lienzo.addEventListener("pointercancel", terminarTrazo);
  lienzo.addEventListener("pointerleave", terminarTrazo);

  /* ------------------------------------------------------ preprocesado */

  function extraerPixeles() {
    var ancho = lienzo.width;
    var alto = lienzo.height;
    var datos = ctx.getImageData(0, 0, ancho, alto).data;

    var minX = ancho;
    var minY = alto;
    var maxX = -1;
    var maxY = -1;

    for (var y = 0; y < alto; y++) {
      for (var x = 0; x < ancho; x++) {
        var alfa = datos[(y * ancho + x) * 4 + 3];
        if (alfa > 24) {
          if (x < minX) { minX = x; }
          if (x > maxX) { maxX = x; }
          if (y < minY) { minY = y; }
          if (y > maxY) { maxY = y; }
        }
      }
    }

    if (maxX < 0) {
      return null;
    }

    var w = maxX - minX + 1;
    var h = maxY - minY + 1;
    var escala = 20 / Math.max(w, h);
    var nw = Math.max(1, Math.round(w * escala));
    var nh = Math.max(1, Math.round(h * escala));

    temp.width = nw;
    temp.height = nh;
    tctx.imageSmoothingEnabled = true;
    tctx.imageSmoothingQuality = "high";
    tctx.clearRect(0, 0, nw, nh);
    tctx.drawImage(lienzo, minX, minY, w, h, 0, 0, nw, nh);

    var td = tctx.getImageData(0, 0, nw, nh).data;
    var suma = 0;
    var sx = 0;
    var sy = 0;
    var x2;
    var y2;
    for (y2 = 0; y2 < nh; y2++) {
      for (x2 = 0; x2 < nw; x2++) {
        var v = td[(y2 * nw + x2) * 4 + 3];
        if (v > 0) {
          suma += v;
          sx += x2 * v;
          sy += y2 * v;
        }
      }
    }

    if (suma === 0) {
      return null;
    }

    var cx = sx / suma;
    var cy = sy / suma;
    var offX = Math.max(0, Math.min(LADO - nw, Math.round(14 - cx)));
    var offY = Math.max(0, Math.min(LADO - nh, Math.round(14 - cy)));

    var pixeles = new Float32Array(LADO * LADO);
    for (y2 = 0; y2 < nh; y2++) {
      for (x2 = 0; x2 < nw; x2++) {
        var valor = td[(y2 * nw + x2) * 4 + 3];
        if (valor > 0) {
          pixeles[(y2 + offY) * LADO + (x2 + offX)] = valor / 255;
        }
      }
    }
    return pixeles;
  }

  /* ------------------------------------------------------------ salida */

  function pintarVista(x) {
    var img = mctx.createImageData(LADO, LADO);
    for (var i = 0; i < LADO * LADO; i++) {
      var v = Math.max(0, Math.min(255, Math.round(x[i] * 255)));
      img.data[i * 4] = v;
      img.data[i * 4 + 1] = v;
      img.data[i * 4 + 2] = v;
      img.data[i * 4 + 3] = 255;
    }
    mctx.putImageData(img, 0, 0);
    vctx.imageSmoothingEnabled = false;
    vctx.clearRect(0, 0, vista.width, vista.height);
    vctx.drawImage(mini, 0, 0, LADO, LADO, 0, 0, vista.width, vista.height);
  }

  var digito = document.getElementById("digito");
  var confianza = document.getElementById("confianza");
  var mensaje = document.getElementById("mensaje");
  var segunda = document.getElementById("segunda");
  var arqPred = document.getElementById("arq-pred");
  var barras = document.getElementById("barras");
  var filas = [];

  for (var d = 0; d < SALIDA; d++) {
    var fila = document.createElement("div");
    fila.className = "fila-barra";
    var etiqueta = document.createElement("span");
    etiqueta.className = "d";
    etiqueta.textContent = d;
    var pista = document.createElement("span");
    pista.className = "pista";
    var relleno = document.createElement("i");
    pista.appendChild(relleno);
    var valor = document.createElement("span");
    valor.className = "pct";
    valor.textContent = "0 %";
    fila.appendChild(etiqueta);
    fila.appendChild(pista);
    fila.appendChild(valor);
    barras.appendChild(fila);
    filas.push({ raiz: fila, relleno: relleno, valor: valor });
  }

  function limpiarSalida() {
    digito.textContent = "?";
    confianza.textContent = "—";
    mensaje.textContent = "Dibuja un dígito para empezar.";
    segunda.textContent = "—";
    arqPred.textContent = "—";
    vctx.clearRect(0, 0, vista.width, vista.height);
    for (var i = 0; i < filas.length; i++) {
      filas[i].raiz.classList.remove("ganadora");
      filas[i].relleno.style.width = "0%";
      filas[i].valor.textContent = "0 %";
    }
  }

  function actualizar() {
    var x;
    if (modoEjemplo && pixelesEjemplo) {
      x = pixelesEjemplo;
    } else {
      x = extraerPixeles();
    }

    if (!x) {
      limpiarSalida();
      return;
    }

    pintarVista(x);

    for (var i = 0; i < ENTRADA; i++) {
      entrada[i] = x[i];
    }
    var p = propagar(entrada);

    var orden = [];
    for (var o = 0; o < SALIDA; o++) {
      orden.push(o);
    }
    orden.sort(function (a, b) {
      return p[b] - p[a];
    });

    var mejor = orden[0];
    var segundo = orden[1];

    digito.textContent = mejor;
    if (digito.classList) {
      digito.classList.remove("pop");
      void digito.offsetWidth;
      digito.classList.add("pop");
    }
    confianza.textContent = pct(p[mejor], 1);

    var conf = p[mejor];
    if (conf >= 0.9) {
      mensaje.textContent = "La red está segura.";
    } else if (conf >= 0.6) {
      mensaje.textContent = "Predicción clara.";
    } else if (conf >= 0.4) {
      mensaje.textContent = "Hay duda: mira la segunda opción.";
    } else {
      mensaje.textContent = "Trazo ambiguo. Prueba otra vez.";
    }

    if (p[segundo] >= 0.05) {
      segunda.textContent = "2.ª opción: " + segundo + " · " + pct(p[segundo], 1);
    } else {
      segunda.textContent = "Sin segunda opción clara";
    }
    arqPred.textContent = mejor;

    for (var k = 0; k < SALIDA; k++) {
      var filaActual = filas[k];
      var valor = p[k];
      filaActual.relleno.style.width = (valor * 100).toFixed(2) + "%";
      filaActual.valor.textContent = valor < 0.0005
        ? "0 %"
        : pct(valor, 1);
      if (k === mejor) {
        filaActual.raiz.classList.add("ganadora");
      } else {
        filaActual.raiz.classList.remove("ganadora");
      }
    }
  }

  /* ------------------------------------------------------------ botones */

  var botonLimpiar = document.getElementById("limpiar");
  botonLimpiar.addEventListener("click", function () {
    ctx.clearRect(0, 0, lienzo.width, lienzo.height);
    modoEjemplo = false;
    pixelesEjemplo = null;
    mostrarGuia();
    limpiarSalida();
  });

  function dibujarMuestraEnLienzo(muestra) {
    var bytes = base64ABytes(muestra.pixeles);
    var img = mctx.createImageData(LADO, LADO);
    for (var i = 0; i < bytes.length; i++) {
      var v = bytes[i];
      img.data[i * 4] = v;
      img.data[i * 4 + 1] = v;
      img.data[i * 4 + 2] = v;
      img.data[i * 4 + 3] = 255;
    }
    mctx.putImageData(img, 0, 0);

    ctx.clearRect(0, 0, lienzo.width, lienzo.height);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(mini, 0, 0, LADO, LADO, 0, 0, lienzo.width, lienzo.height);

    pixelesEjemplo = new Float32Array(LADO * LADO);
    for (var j = 0; j < bytes.length; j++) {
      pixelesEjemplo[j] = bytes[j] / 255;
    }
    modoEjemplo = true;
    ocultarGuia();
    actualizar();
  }

  var botonEjemplo = document.getElementById("ejemplo");
  botonEjemplo.addEventListener("click", function () {
    var correctas = M.muestras.filter(function (m) {
      return m.d === m.pred;
    });
    var lista = correctas.length ? correctas : M.muestras;
    var elegida = lista[Math.floor(Math.random() * lista.length)];
    dibujarMuestraEnLienzo(elegida);
  });

  /* ------------------------------------------------------------ métricas */

  function llenarMetricas() {
    var val = M.historial.validacion || [];
    var mejorVal = 0;
    for (var i = 0; i < val.length; i++) {
      if (val[i] > mejorVal) {
        mejorVal = val[i];
      }
    }
    var segundos = 0;
    for (var j = 0; j < M.historial.segundos.length; j++) {
      segundos += M.historial.segundos[j];
    }

    document.getElementById("chip-exactitud").textContent = pct(M.exactitud, 2);
    document.getElementById("m-exactitud").textContent = pct(M.exactitud, 2);
    document.getElementById("m-f1").textContent = decimal(M.f1Macro, 4);
    document.getElementById("m-val").textContent = pct(mejorVal, 2);
    document.getElementById("m-tiempo").textContent = Math.round(segundos) + " s";

    var errores = M.totalPrueba - M.aciertos;
    document.getElementById("r-aciertos").textContent = miles(M.aciertos);
    document.getElementById("r-errores").textContent = miles(errores);

    var mejor = M.porClase[0];
    var peor = M.porClase[0];
    for (var k = 1; k < M.porClase.length; k++) {
      if (M.porClase[k].f1 > mejor.f1) {
        mejor = M.porClase[k];
      }
      if (M.porClase[k].f1 < peor.f1) {
        peor = M.porClase[k];
      }
    }
    document.getElementById("r-mejor").textContent =
      mejor.d + " · " + pct(mejor.f1, 1);
    document.getElementById("r-peor").textContent =
      peor.d + " · " + pct(peor.f1, 1);
  }

  function llenarTablaClases() {
    var tabla = document.getElementById("tabla-clases");
    var cabecera = document.createElement("thead");
    var fila = document.createElement("tr");
    ["Dígito", "Precisión", "Recall", "F1"].forEach(function (texto) {
      var th = document.createElement("th");
      th.textContent = texto;
      fila.appendChild(th);
    });
    cabecera.appendChild(fila);
    tabla.appendChild(cabecera);

    var cuerpo = document.createElement("tbody");
    M.porClase.forEach(function (c) {
      var tr = document.createElement("tr");
      var td = document.createElement("td");
      td.textContent = c.d;
      tr.appendChild(td);
      [c.precision, c.recall, c.f1].forEach(function (v) {
        var celda = document.createElement("td");
        celda.textContent = pct(v, 2);
        tr.appendChild(celda);
      });
      cuerpo.appendChild(tr);
    });
    tabla.appendChild(cuerpo);
  }

  function llenarMatriz() {
    var tabla = document.getElementById("matriz");
    var cabecera = document.createElement("thead");
    var fila = document.createElement("tr");
    var esquina = document.createElement("th");
    esquina.className = "esquina";
    esquina.textContent = "real \\ pred";
    fila.appendChild(esquina);
    for (var c = 0; c < SALIDA; c++) {
      var th = document.createElement("th");
      th.textContent = c;
      fila.appendChild(th);
    }
    cabecera.appendChild(fila);
    tabla.appendChild(cabecera);

    var cuerpo = document.createElement("tbody");
    for (var real = 0; real < SALIDA; real++) {
      var tr = document.createElement("tr");
      var encabezado = document.createElement("th");
      encabezado.textContent = real;
      tr.appendChild(encabezado);
      for (var pred = 0; pred < SALIDA; pred++) {
        var td = document.createElement("td");
        var n = M.matriz[real][pred];
        td.textContent = n === 0 ? "·" : n;
        if (real === pred) {
          td.className = "diag";
        } else if (n > 0) {
          td.className = "error";
          td.style.background = "rgba(255, 115, 115, " +
            Math.min(0.42, 0.06 + n / 45).toFixed(2) + ")";
          td.title = "Real " + real + " predicho " + pred + ": " + n;
        } else {
          td.className = "cero";
        }
        tr.appendChild(td);
      }
      cuerpo.appendChild(tr);
    }
    tabla.appendChild(cuerpo);
  }

  function analizarConfusiones() {
    var lista = [];
    for (var real = 0; real < SALIDA; real++) {
      for (var pred = 0; pred < SALIDA; pred++) {
        if (real !== pred && M.matriz[real][pred] > 0) {
          lista.push({ real: real, pred: pred, n: M.matriz[real][pred] });
        }
      }
    }
    lista.sort(function (a, b) { return b.n - a.n; });
    var top = lista.slice(0, 5);

    var parrafo = document.getElementById("analisis-confusiones");
    if (!parrafo || !top.length) {
      return;
    }
    var partes = top.map(function (c) {
      return "el <b>" + c.real + "</b> con <b>" + c.pred + "</b> (" + c.n +
        (c.n === 1 ? " caso" : " casos") + ")";
    });
    var texto = "Los errores se concentran en trazos parecidos: ";
    if (partes.length === 1) {
      texto += partes[0];
    } else {
      texto += partes.slice(0, -1).join(", ") + " y " + partes[partes.length - 1];
    }
    texto += ".";
    parrafo.innerHTML = texto;
  }

  /* ------------------------------------------------------------ gráficas */

  var AZUL = "#4de3ff";
  var AMBAR = "#ffb454";
  var VIOLETA = "#9d7bff";
  var REJILLA = "rgba(120, 190, 255, 0.12)";
  var TEXTO = "#6f86a3";

  function prepararLienzo(canvas) {
    var ancho = 760;
    var alto = 250;
    var dpr = Math.min(2, window.devicePixelRatio || 1);
    canvas.width = Math.round(ancho * dpr);
    canvas.height = Math.round(alto * dpr);
    var c = canvas.getContext("2d");
    c.setTransform(dpr, 0, 0, dpr, 0, 0);
    c.clearRect(0, 0, ancho, alto);
    return { c: c, ancho: ancho, alto: alto };
  }

  function dibujarGrafica(canvas, series, minimo, maximo, sufijo) {
    var p = prepararLienzo(canvas);
    var c = p.c;
    var izq = 48;
    var der = 14;
    var arriba = 14;
    var abajo = 30;
    var anchoUtil = p.ancho - izq - der;
    var altoUtil = p.alto - arriba - abajo;
    var n = series[0].valores.length;
    var i;

    c.font = "11px 'Cascadia Code', Consolas, monospace";
    c.textBaseline = "middle";

    for (i = 0; i <= 4; i++) {
      var y = arriba + (altoUtil * i) / 4;
      c.strokeStyle = REJILLA;
      c.lineWidth = 1;
      c.beginPath();
      c.moveTo(izq, y + 0.5);
      c.lineTo(izq + anchoUtil, y + 0.5);
      c.stroke();

      var valor = maximo - ((maximo - minimo) * i) / 4;
      c.fillStyle = TEXTO;
      c.textAlign = "right";
      var etiqueta = sufijo === "%"
        ? Math.round(valor) + " %"
        : valor.toFixed(2).replace(".", ",");
      c.fillText(etiqueta, izq - 8, y);
    }

    for (i = 0; i < n; i++) {
      var x = izq + (anchoUtil * i) / Math.max(1, n - 1);
      c.fillStyle = TEXTO;
      c.textAlign = "center";
      c.fillText(String(i + 1), x, arriba + altoUtil + 16);
    }

    series.forEach(function (serie) {
      c.strokeStyle = serie.color;
      c.lineWidth = 2;
      c.lineJoin = "round";
      c.beginPath();
      serie.valores.forEach(function (v, k) {
        var x = izq + (anchoUtil * k) / Math.max(1, n - 1);
        var y = arriba + altoUtil * (1 - (v - minimo) / (maximo - minimo));
        if (k === 0) {
          c.moveTo(x, y);
        } else {
          c.lineTo(x, y);
        }
      });
      c.stroke();

      serie.valores.forEach(function (v, k) {
        var x = izq + (anchoUtil * k) / Math.max(1, n - 1);
        var y = arriba + altoUtil * (1 - (v - minimo) / (maximo - minimo));
        c.fillStyle = serie.color;
        c.beginPath();
        c.arc(x, y, 2.6, 0, Math.PI * 2);
        c.fill();
      });
    });

    c.strokeStyle = "rgba(120, 190, 255, 0.2)";
    c.lineWidth = 1;
    c.beginPath();
    c.moveTo(izq, arriba);
    c.lineTo(izq, arriba + altoUtil);
    c.lineTo(izq + anchoUtil, arriba + altoUtil);
    c.stroke();
  }

  function dibujarGraficas() {
    var entrenamiento = M.historial.entrenamiento.map(function (v) {
      return v * 100;
    });
    var validacion = M.historial.validacion.map(function (v) {
      return v * 100;
    });
    var perdida = M.historial.perdida;

    var menor = Math.min.apply(null, entrenamiento.concat(validacion));
    var minimoAcc = Math.max(0, Math.floor(menor / 2) * 2 - 2);
    dibujarGrafica(document.getElementById("curvaAcc"), [
      { valores: entrenamiento, color: AZUL },
      { valores: validacion, color: AMBAR }
    ], minimoAcc, 100, "%");

    var maxPerdida = Math.max.apply(null, perdida);
    dibujarGrafica(document.getElementById("curvaPerdida"), [
      { valores: perdida, color: VIOLETA }
    ], 0, maxPerdida * 1.12, "");
  }

  /* ------------------------------------------------------------ registro */

  var REGISTRO = [
    "============================================================",
    "  DigitLab - reconocimiento de digitos manuscritos",
    "  Red neuronal 784-128-10 implementada en Java",
    "============================================================",
    "",
    "Entrenamiento: 55000 imagenes | validacion: 5000 | prueba: 10000",
    "Epocas: 10 | lote: 32 | lr: 0.050 | L2: 1e-4 | momento: 0.9",
    "",
    "Epoca  1/10 | perdida 0.2284 | train 92.89 % | val 96.32 % |  5.1 s",
    "Epoca  2/10 | perdida 0.1059 | train 96.71 % | val 96.76 % |  4.9 s",
    "Epoca  3/10 | perdida 0.0746 | train 97.62 % | val 97.48 % |  4.9 s",
    "Epoca  4/10 | perdida 0.0549 | train 98.25 % | val 97.60 % |  4.9 s",
    "Epoca  5/10 | perdida 0.0399 | train 98.76 % | val 98.00 % |  5.0 s",
    "Epoca  6/10 | perdida 0.0326 | train 99.03 % | val 98.08 % |  5.0 s",
    "Epoca  7/10 | perdida 0.0248 | train 99.26 % | val 97.98 % |  5.0 s",
    "Epoca  8/10 | perdida 0.0209 | train 99.41 % | val 97.90 % |  5.0 s",
    "Epoca  9/10 | perdida 0.0171 | train 99.60 % | val 98.26 % |  5.1 s",
    "Epoca 10/10 | perdida 0.0134 | train 99.76 % | val 98.26 % |  5.0 s",
    "",
    "Mejor validacion: 98.26 %",
    "Exactitud en prueba: 98.03 % | F1 macro: 0.9802",
    "Tiempo total: 50 s en CPU (Java 8)"
  ].join("\n");

  /* ------------------------------------------------------------ arranque */

  function iniciar() {
    var log = document.getElementById("log-entrenamiento");
    if (log) {
      log.textContent = REGISTRO;
    }

    llenarMetricas();
    llenarTablaClases();
    llenarMatriz();
    analizarConfusiones();
    dibujarGraficas();
    limpiarSalida();

    var galeria = document.getElementById("galeria");
    M.muestras.forEach(function (m) {
      var boton = document.createElement("button");
      boton.type = "button";
      boton.className = "muestra" + (m.d !== m.pred ? " fallo" : "");
      boton.title = "Real " + m.d + " · predicho " + m.pred +
        " · confianza " + pct(m.conf, 1);

      var c = document.createElement("canvas");
      c.width = 56;
      c.height = 56;
      var cc = c.getContext("2d");
      var bytes = base64ABytes(m.pixeles);
      var img = cc.createImageData(LADO, LADO);
      for (var i = 0; i < bytes.length; i++) {
        img.data[i * 4] = bytes[i];
        img.data[i * 4 + 1] = bytes[i];
        img.data[i * 4 + 2] = bytes[i];
        img.data[i * 4 + 3] = 255;
      }
      var aparte = document.createElement("canvas");
      aparte.width = LADO;
      aparte.height = LADO;
      aparte.getContext("2d").putImageData(img, 0, 0);
      cc.imageSmoothingEnabled = true;
      cc.imageSmoothingQuality = "high";
      cc.drawImage(aparte, 0, 0, LADO, LADO, 0, 0, 56, 56);

      var texto = document.createElement("span");
      texto.textContent = m.d + " → " + m.pred;

      boton.appendChild(c);
      boton.appendChild(texto);
      boton.addEventListener("click", function () {
        dibujarMuestraEnLienzo(m);
        var demo = document.getElementById("demo");
        if (demo && demo.scrollIntoView) {
          demo.scrollIntoView({ behavior: "smooth", block: "start" });
        }
      });
      galeria.appendChild(boton);
    });

    var enlaces = Array.prototype.slice.call(
      document.querySelectorAll(".menu a")
    );
    var secciones = enlaces.map(function (a) {
      return document.querySelector(a.getAttribute("href"));
    }).filter(Boolean);

    if ("IntersectionObserver" in window && secciones.length) {
      var observador = new IntersectionObserver(function (entradas) {
        entradas.forEach(function (entrada) {
          if (entrada.isIntersecting) {
            var indice = secciones.indexOf(entrada.target);
            enlaces.forEach(function (a, k) {
              a.classList.toggle("activo", k === indice);
            });
          }
        });
      }, { rootMargin: "-45% 0px -50% 0px", threshold: 0 });
      secciones.forEach(function (s) {
        observador.observe(s);
      });
    }

    var temporizador = null;
    window.addEventListener("resize", function () {
      clearTimeout(temporizador);
      temporizador = setTimeout(dibujarGraficas, 180);
    });

    if (/[?&]ejemplo=1/.test(window.location.search)) {
      var primera = null;
      for (var i = 0; i < M.muestras.length; i++) {
        if (M.muestras[i].d === M.muestras[i].pred) {
          primera = M.muestras[i];
          break;
        }
      }
      if (primera) {
        dibujarMuestraEnLienzo(primera);
      }
    }
  }

  iniciar();
})();
