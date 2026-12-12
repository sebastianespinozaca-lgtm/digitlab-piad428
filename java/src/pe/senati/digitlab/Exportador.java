package pe.senati.digitlab;

import java.io.BufferedWriter;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.OutputStreamWriter;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Base64;
import java.util.List;
import java.util.Locale;

/** Exporta el modelo entrenado y las metricas a un archivo JavaScript. */
public final class Exportador {

    private Exportador() {
    }

    public static void exportar(String carpeta, RedNeuronal red, Mnist.Datos test,
                                Metricas metricas, float[][] historia, int epocas)
            throws IOException {
        File dir = new File(carpeta);
        if (!dir.exists() && !dir.mkdirs()) {
            throw new IOException("No se pudo crear la carpeta " + carpeta);
        }

        StringBuilder js = new StringBuilder(900_000);
        js.append("/* Modelo exportado por DigitLab. No editar a mano. */\n");
        js.append("window.DIGITLAB = {\n");
        js.append("  generado: \"").append(java.time.LocalDateTime.now()
                .withNano(0).toString().replace('T', ' ')).append("\",\n");
        js.append("  arquitectura: [").append(red.entrada).append(", ")
                .append(red.ocultas).append(", ").append(red.salida).append("],\n");
        js.append("  epocas: ").append(epocas).append(",\n");
        js.append("  totalPrueba: ").append(metricas.total).append(",\n");
        js.append("  aciertos: ").append(metricas.aciertos).append(",\n");
        js.append("  exactitud: ").append(num(metricas.exactitud, 5)).append(",\n");
        js.append("  f1Macro: ").append(num(metricas.f1Macro, 5)).append(",\n");

        js.append("  historial: {\n");
        js.append("    perdida: ").append(arreglo(historia, 0)).append(",\n");
        js.append("    entrenamiento: ").append(arreglo(historia, 1)).append(",\n");
        js.append("    validacion: ").append(arreglo(historia, 2)).append(",\n");
        js.append("    segundos: ").append(arreglo(historia, 3)).append("\n");
        js.append("  },\n");

        js.append("  matriz: [\n");
        for (int f = 0; f < 10; f++) {
            js.append("    [");
            for (int c = 0; c < 10; c++) {
                if (c > 0) {
                    js.append(", ");
                }
                js.append(metricas.matriz[f][c]);
            }
            js.append("]").append(f < 9 ? ",\n" : "\n");
        }
        js.append("  ],\n");

        js.append("  porClase: [\n");
        for (int c = 0; c < 10; c++) {
            js.append("    {d: ").append(c)
                    .append(", precision: ").append(num(metricas.precisionClase[c], 4))
                    .append(", recall: ").append(num(metricas.recallClase[c], 4))
                    .append(", f1: ").append(num(metricas.f1Clase[c], 4))
                    .append("}").append(c < 9 ? ",\n" : "\n");
        }
        js.append("  ],\n");

        js.append("  pesos: {\n");
        js.append("    w1: \"").append(base64(red.w1())).append("\",\n");
        js.append("    b1: \"").append(base64(red.b1())).append("\",\n");
        js.append("    w2: \"").append(base64(red.w2())).append("\",\n");
        js.append("    b2: \"").append(base64(red.b2())).append("\"\n");
        js.append("  },\n");

        js.append("  muestras: [\n");
        List<Muestra> muestras = elegirMuestras(red, test, 30);
        for (int i = 0; i < muestras.size(); i++) {
            Muestra m = muestras.get(i);
            js.append("    {d: ").append(m.real)
                    .append(", pred: ").append(m.predicho)
                    .append(", conf: ").append(num(m.confianza, 4))
                    .append(", pixeles: \"").append(Base64.getEncoder().encodeToString(m.pixeles))
                    .append("\"}").append(i < muestras.size() - 1 ? ",\n" : "\n");
        }
        js.append("  ]\n");
        js.append("};\n");

        File destino = new File(dir, "modelo.js");
        try (BufferedWriter out = new BufferedWriter(new OutputStreamWriter(
                new FileOutputStream(destino), StandardCharsets.UTF_8))) {
            out.write(js.toString());
        }
        System.out.println("Modelo exportado: " + destino.getAbsolutePath());
    }

    private static List<Muestra> elegirMuestras(RedNeuronal red, Mnist.Datos test, int maximo) {
        List<Muestra> salida = new ArrayList<>();
        int[] porClase = new int[10];
        float[] x = new float[red.entrada];
        float[][] probabilidades = new float[test.n][];

        for (int i = 0; i < test.n; i++) {
            red.normalizar(test.imagenes[i], x);
            red.adelante(x);
            probabilidades[i] = red.probabilidades().clone();
        }

        // Hasta 2 aciertos por digito.
        for (int i = 0; i < test.n && salida.size() < maximo; i++) {
            int real = test.etiquetas[i];
            int pred = RedNeuronal.argmax(probabilidades[i]);
            if (real == pred && porClase[real] < 2) {
                salida.add(new Muestra(test.imagenes[i], real, pred, probabilidades[i][pred]));
                porClase[real]++;
            }
        }
        // Algunos errores para analizarlos en la pagina.
        int errores = 0;
        for (int i = 0; i < test.n && errores < 6; i++) {
            int real = test.etiquetas[i];
            int pred = RedNeuronal.argmax(probabilidades[i]);
            if (real != pred) {
                salida.add(new Muestra(test.imagenes[i], real, pred, probabilidades[i][pred]));
                errores++;
            }
        }
        return salida;
    }

    private static final class Muestra {
        final byte[] pixeles;
        final int real;
        final int predicho;
        final float confianza;

        Muestra(byte[] pixeles, int real, int predicho, float confianza) {
            this.pixeles = pixeles.clone();
            this.real = real;
            this.predicho = predicho;
            this.confianza = confianza;
        }
    }

    private static String arreglo(float[][] historia, int columna) {
        StringBuilder sb = new StringBuilder("[");
        for (int i = 0; i < historia.length; i++) {
            if (i > 0) {
                sb.append(", ");
            }
            sb.append(num(historia[i][columna], columna == 0 ? 5 : 4));
        }
        return sb.append("]").toString();
    }

    private static String num(float valor, int decimales) {
        return String.format(Locale.US, "%." + decimales + "f", valor);
    }

    private static String base64(float[] valores) {
        ByteBuffer bb = ByteBuffer.allocate(valores.length * 4).order(ByteOrder.LITTLE_ENDIAN);
        for (float v : valores) {
            bb.putFloat(v);
        }
        return Base64.getEncoder().encodeToString(bb.array());
    }
}
