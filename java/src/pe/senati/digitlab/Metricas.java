package pe.senati.digitlab;

/** Matriz de confusion y metricas por clase. */
public final class Metricas {

    public final int[][] matriz;
    public final int total;
    public final int aciertos;
    public final float exactitud;
    public final float f1Macro;
    public final float[] precisionClase;
    public final float[] recallClase;
    public final float[] f1Clase;

    private Metricas(int[][] matriz) {
        this.matriz = matriz;
        int n = 0;
        int bien = 0;
        for (int real = 0; real < 10; real++) {
            for (int pred = 0; pred < 10; pred++) {
                n += matriz[real][pred];
                if (real == pred) {
                    bien += matriz[real][pred];
                }
            }
        }
        this.total = n;
        this.aciertos = bien;
        this.exactitud = n == 0 ? 0f : (float) bien / n;

        precisionClase = new float[10];
        recallClase = new float[10];
        f1Clase = new float[10];
        float sumaF1 = 0f;
        for (int c = 0; c < 10; c++) {
            int vp = matriz[c][c];
            int predichos = 0;
            int reales = 0;
            for (int k = 0; k < 10; k++) {
                predichos += matriz[k][c];
                reales += matriz[c][k];
            }
            precisionClase[c] = predichos == 0 ? 0f : (float) vp / predichos;
            recallClase[c] = reales == 0 ? 0f : (float) vp / reales;
            float p = precisionClase[c];
            float r = recallClase[c];
            f1Clase[c] = (p + r) == 0f ? 0f : 2f * p * r / (p + r);
            sumaF1 += f1Clase[c];
        }
        this.f1Macro = sumaF1 / 10f;
    }

    public static Metricas calcular(RedNeuronal red, Mnist.Datos datos) {
        int[][] matriz = new int[10][10];
        float[] x = new float[red.entrada];
        for (int i = 0; i < datos.n; i++) {
            red.normalizar(datos.imagenes[i], x);
            red.adelante(x);
            int pred = RedNeuronal.argmax(red.probabilidades());
            matriz[datos.etiquetas[i]][pred]++;
        }
        return new Metricas(matriz);
    }

    public void imprimir() {
        System.out.println();
        System.out.println("Matriz de confusion (filas = real, columnas = predicho)");
        System.out.print("       ");
        for (int c = 0; c < 10; c++) {
            System.out.printf("%6d", c);
        }
        System.out.println();
        for (int f = 0; f < 10; f++) {
            System.out.printf("  %2d | ", f);
            for (int c = 0; c < 10; c++) {
                System.out.printf("%6d", matriz[f][c]);
            }
            System.out.println();
        }
        System.out.println();
        System.out.printf("Exactitud: %.2f %% | F1 macro: %.4f%n",
                exactitud * 100f, f1Macro);
        System.out.println("Clase   Precision   Recall      F1");
        for (int c = 0; c < 10; c++) {
            System.out.printf("  %d     %8.2f %% %8.2f %% %8.2f %%%n",
                    c, precisionClase[c] * 100f, recallClase[c] * 100f, f1Clase[c] * 100f);
        }
    }
}
