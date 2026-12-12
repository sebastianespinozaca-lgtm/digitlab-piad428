package pe.senati.digitlab;

import java.io.DataInputStream;
import java.io.FileInputStream;
import java.io.IOException;
import java.util.zip.GZIPInputStream;

/** Lector de los archivos IDX de MNIST (imagenes 28x28 y etiquetas). */
public final class Mnist {

    public static final int LADO = 28;
    public static final int PIXELES = LADO * LADO;

    private Mnist() {
    }

    public static final class Datos {
        public final int n;
        public final byte[][] imagenes;
        public final int[] etiquetas;

        Datos(int n, byte[][] imagenes, int[] etiquetas) {
            this.n = n;
            this.imagenes = imagenes;
            this.etiquetas = etiquetas;
        }
    }

    /** Toma una porcion contigua del conjunto (para separar validacion). */
    public static Datos subconjunto(Datos datos, int desde, int hasta) {
        int n = Math.max(0, hasta - desde);
        byte[][] imagenes = new byte[n][];
        int[] etiquetas = new int[n];
        for (int i = 0; i < n; i++) {
            imagenes[i] = datos.imagenes[desde + i];
            etiquetas[i] = datos.etiquetas[desde + i];
        }
        return new Datos(n, imagenes, etiquetas);
    }

    public static Datos cargar(String rutaImagenes, String rutaEtiquetas, int limite)
            throws IOException {
        int[] cab = cabeceraImagenes(rutaImagenes);
        int total = cab[0];
        int filas = cab[1];
        int columnas = cab[2];
        if (filas != LADO || columnas != LADO) {
            throw new IOException("Se esperaban imagenes de 28x28, llegaron " + filas + "x" + columnas);
        }
        int n = Math.min(total, limite <= 0 ? total : limite);

        byte[] crudo = new byte[n * PIXELES];
        try (DataInputStream in = new DataInputStream(
                new GZIPInputStream(new FileInputStream(rutaImagenes)))) {
            comprobar(in.readInt(), 2051, "imagenes");
            in.readInt();
            in.readInt();
            in.readInt();
            in.readFully(crudo);
        }

        byte[] etiquetas = new byte[n];
        try (DataInputStream in = new DataInputStream(
                new GZIPInputStream(new FileInputStream(rutaEtiquetas)))) {
            comprobar(in.readInt(), 2049, "etiquetas");
            in.readInt();
            in.readFully(etiquetas);
        }

        byte[][] imagenes = new byte[n][PIXELES];
        int[] clases = new int[n];
        for (int i = 0; i < n; i++) {
            System.arraycopy(crudo, i * PIXELES, imagenes[i], 0, PIXELES);
            clases[i] = etiquetas[i] & 0xFF;
        }
        return new Datos(n, imagenes, clases);
    }

    private static int[] cabeceraImagenes(String ruta) throws IOException {
        try (DataInputStream in = new DataInputStream(
                new GZIPInputStream(new FileInputStream(ruta)))) {
            comprobar(in.readInt(), 2051, "imagenes");
            return new int[]{in.readInt(), in.readInt(), in.readInt()};
        }
    }

    private static void comprobar(int valor, int esperado, String que) throws IOException {
        if (valor != esperado) {
            throw new IOException("Cabecera invalida en " + que + ": " + valor);
        }
    }
}
