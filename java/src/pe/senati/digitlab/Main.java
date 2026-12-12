package pe.senati.digitlab;

import java.io.File;
import java.util.Locale;

/**
 * DigitLab - reconocimiento de digitos manuscritos con una red neuronal.
 * Curso PIAD-428 - Inteligencia Artificial con Machine Learning en Java.
 */
public final class Main {

    private static final String IMAGENES_TRAIN = "train-images-idx3-ubyte.gz";
    private static final String ETIQUETAS_TRAIN = "train-labels-idx1-ubyte.gz";
    private static final String IMAGENES_TEST = "t10k-images-idx3-ubyte.gz";
    private static final String ETIQUETAS_TEST = "t10k-labels-idx1-ubyte.gz";

    public static void main(String[] args) throws Exception {
        String datos = "datos";
        String modelo = "modelo/modelo.bin";
        String historial = "modelo/historial.csv";
        String exportar = null;
        boolean entrenar = false;
        boolean evaluar = false;
        int epocas = 10;
        int ocultas = 128;
        int lote = 32;
        int limiteTrain = 60000;
        int limiteTest = 10000;
        int validacion = 5000;
        float lr = 0.05f;

        for (int i = 0; i < args.length; i++) {
            String a = args[i];
            switch (a) {
                case "--entrenar":
                    entrenar = true;
                    break;
                case "--evaluar":
                    evaluar = true;
                    break;
                case "--datos":
                    datos = args[++i];
                    break;
                case "--modelo":
                    modelo = args[++i];
                    break;
                case "--exportar":
                    exportar = args[++i];
                    break;
                case "--epocas":
                    epocas = Integer.parseInt(args[++i]);
                    break;
                case "--ocultas":
                    ocultas = Integer.parseInt(args[++i]);
                    break;
                case "--lote":
                    lote = Integer.parseInt(args[++i]);
                    break;
                case "--lr":
                    lr = Float.parseFloat(args[++i]);
                    break;
                case "--limite":
                    limiteTrain = Integer.parseInt(args[++i]);
                    break;
                case "--prueba":
                    limiteTest = Integer.parseInt(args[++i]);
                    break;
                case "--validacion":
                    validacion = Integer.parseInt(args[++i]);
                    break;
                case "--ayuda":
                case "-h":
                    ayuda();
                    return;
                default:
                    System.err.println("Opcion desconocida: " + a);
                    ayuda();
                    return;
            }
        }

        if (!entrenar && !evaluar && exportar == null) {
            ayuda();
            return;
        }

        banner();

        if (entrenar) {
            verificarDatos(datos, true);
            Mnist.Datos train = Mnist.cargar(
                    new File(datos, IMAGENES_TRAIN).getPath(),
                    new File(datos, ETIQUETAS_TRAIN).getPath(), limiteTrain);
            Mnist.Datos test = Mnist.cargar(
                    new File(datos, IMAGENES_TEST).getPath(),
                    new File(datos, ETIQUETAS_TEST).getPath(), limiteTest);

            int nVal = Math.min(validacion, Math.max(0, train.n / 4));
            Mnist.Datos validacionDatos = Mnist.subconjunto(train, train.n - nVal, train.n);
            Mnist.Datos entrenamiento = Mnist.subconjunto(train, 0, train.n - nVal);

            System.out.printf(Locale.US,
                    "Entrenamiento: %d imagenes | validacion: %d | prueba: %d | %d ocultas%n",
                    entrenamiento.n, validacionDatos.n, test.n, ocultas);
            System.out.printf(Locale.US, "Epocas: %d | lote: %d | lr: %.3f | L2: 1e-4 | momento: 0.9%n%n",
                    epocas, lote, lr);

            RedNeuronal red = new RedNeuronal(Mnist.PIXELES, ocultas, 10, 428L);
            long t0 = System.currentTimeMillis();
            RedNeuronal.Historia h = red.entrenar(entrenamiento, validacionDatos,
                    epocas, lote, lr, 1e-4f, 0.9f, 428L);
            long segundos = (System.currentTimeMillis() - t0) / 1000;

            new File(modelo).getAbsoluteFile().getParentFile().mkdirs();
            Modelo.guardar(red, modelo);
            Modelo.guardarHistoria(h, historial);

            Metricas metricas = Metricas.calcular(red, test);
            System.out.printf(Locale.US, "%nMejor validacion: %.2f %% | exactitud en prueba: %.2f %% | F1 macro: %.4f | %d s%n",
                    h.mejorPrecision * 100f, metricas.exactitud * 100f,
                    metricas.f1Macro, segundos);
            metricas.imprimir();

            if (exportar != null) {
                float[][] filas = Modelo.leerHistoria(historial);
                Exportador.exportar(exportar, red, test, metricas, filas, epocas);
            }
            return;
        }

        RedNeuronal red = Modelo.cargar(modelo);
        verificarDatos(datos, false);
        Mnist.Datos test = Mnist.cargar(
                new File(datos, IMAGENES_TEST).getPath(),
                new File(datos, ETIQUETAS_TEST).getPath(), limiteTest);
        Metricas metricas = Metricas.calcular(red, test);
        System.out.printf(Locale.US, "Modelo: %s | %d-%d-%d%n",
                modelo, red.entrada, red.ocultas, red.salida);
        metricas.imprimir();

        if (exportar != null) {
            float[][] filas = Modelo.leerHistoria(historial);
            Exportador.exportar(exportar, red, test, metricas, filas, filas.length);
        }
    }

    private static void verificarDatos(String carpeta, boolean entrenar) {
        String[] necesarios = entrenar
                ? new String[] {IMAGENES_TRAIN, ETIQUETAS_TRAIN, IMAGENES_TEST, ETIQUETAS_TEST}
                : new String[] {IMAGENES_TEST, ETIQUETAS_TEST};
        for (String archivo : necesarios) {
            if (!new File(carpeta, archivo).isFile()) {
                System.err.println("No se encontro el archivo: "
                        + new File(carpeta, archivo).getPath());
                System.err.println();
                System.err.println("Descarga MNIST con descargar_datos.bat o pasa la carpeta");
                System.err.println("donde estan los archivos IDX con --datos <carpeta>.");
                System.exit(1);
            }
        }
    }

    private static void banner() {
        System.out.println("==================================================================");
        System.out.println("  DigitLab - reconocimiento de digitos manuscritos");
        System.out.println("  Red neuronal 784-128-10 implementada en Java, sin librerias");
        System.out.println("  PIAD-428 - Inteligencia Artificial con Machine Learning en Java");
        System.out.println("==================================================================");
        System.out.println();
    }

    private static void ayuda() {
        System.out.println("DigitLab - reconocimiento de digitos con una red neuronal en Java");
        System.out.println();
        System.out.println("  --entrenar              entrena la red con MNIST y guarda el modelo");
        System.out.println("  --evaluar               evalua el modelo guardado");
        System.out.println("  --exportar <carpeta>    exporta modelo.js con pesos y metricas");
        System.out.println("  --datos <carpeta>       carpeta con los archivos IDX (defecto: datos)");
        System.out.println("  --modelo <archivo>      ruta del modelo (defecto: modelo/modelo.bin)");
        System.out.println("  --epocas <n>            epocas de entrenamiento (defecto: 8)");
        System.out.println("  --ocultas <n>           neuronas ocultas (defecto: 128)");
        System.out.println("  --lote <n>              tamano del mini-lote (defecto: 32)");
        System.out.println("  --lr <f>                tasa de aprendizaje (defecto: 0.05)");
        System.out.println("  --limite <n>            maximo de imagenes de entrenamiento");
        System.out.println("  --prueba <n>            maximo de imagenes de prueba");
        System.out.println("  --validacion <n>        imagenes apartadas para validacion (defecto: 5000)");
        System.out.println();
        System.out.println("Ejemplo:");
        System.out.println("  java -jar digitlab.jar --entrenar --epocas 8 --exportar ..\\web");
    }
}
