package pe.senati.digitlab;

import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.FileReader;
import java.io.FileWriter;
import java.io.IOException;

/** Guarda y carga los pesos y el historial de entrenamiento. */
public final class Modelo {

    private static final int MAGIA = 0x44474C42; // "DGLB"

    private Modelo() {
    }

    public static void guardar(RedNeuronal red, String ruta) throws IOException {
        try (DataOutputStream out = new DataOutputStream(
                new BufferedOutputStream(new FileOutputStream(ruta)))) {
            out.writeInt(MAGIA);
            out.writeInt(1);
            out.writeInt(red.entrada);
            out.writeInt(red.ocultas);
            out.writeInt(red.salida);
            float[] pesos = red.volcarPesos();
            for (float p : pesos) {
                out.writeFloat(p);
            }
        }
    }

    public static RedNeuronal cargar(String ruta) throws IOException {
        try (DataInputStream in = new DataInputStream(
                new BufferedInputStream(new FileInputStream(ruta)))) {
            if (in.readInt() != MAGIA) {
                throw new IOException("El archivo no es un modelo de DigitLab");
            }
            in.readInt();
            int entrada = in.readInt();
            int ocultas = in.readInt();
            int salida = in.readInt();
            int total = entrada * ocultas + ocultas + salida * ocultas + salida;
            float[] pesos = new float[total];
            for (int i = 0; i < total; i++) {
                pesos[i] = in.readFloat();
            }
            RedNeuronal red = new RedNeuronal(entrada, ocultas, salida, 1L);
            red.cargarPesos(pesos);
            return red;
        }
    }

    public static void guardarHistoria(RedNeuronal.Historia h, String ruta) throws IOException {
        try (BufferedWriter out = new BufferedWriter(new FileWriter(ruta))) {
            out.write("epoca,perdida,train,validacion,segundos");
            out.newLine();
            for (int i = 0; i < h.epocas; i++) {
                out.write(String.format("%d,%.6f,%.6f,%.6f,%.3f",
                        i + 1, h.perdida[i], h.precisionEntrenamiento[i],
                        h.precisionValidacion[i], h.segundos[i]));
                out.newLine();
            }
        }
    }

    /** Devuelve [epocas][5] con perdida, train, test y segundos. */
    public static float[][] leerHistoria(String ruta) throws IOException {
        java.util.List<float[]> filas = new java.util.ArrayList<>();
        try (BufferedReader in = new BufferedReader(new FileReader(ruta))) {
            String linea = in.readLine();
            while ((linea = in.readLine()) != null) {
                if (linea.trim().isEmpty()) {
                    continue;
                }
                String[] partes = linea.split(",");
                filas.add(new float[]{
                        Float.parseFloat(partes[1]),
                        Float.parseFloat(partes[2]),
                        Float.parseFloat(partes[3]),
                        Float.parseFloat(partes[4])
                });
            }
        }
        return filas.toArray(new float[0][]);
    }
}
