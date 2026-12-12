package pe.senati.digitlab;

import java.util.Random;

/**
 * Perceptron multicapa 784 - ocultas - 10.
 * Activacion ReLU en la capa oculta, softmax en la salida y entrenamiento
 * con descenso de gradiente estocastico por mini-lotes y momento.
 */
public final class RedNeuronal {

    public final int entrada;
    public final int ocultas;
    public final int salida;

    private final float[] w1;
    private final float[] b1;
    private final float[] w2;
    private final float[] b2;

    private final float[] gw1;
    private final float[] gb1;
    private final float[] gw2;
    private final float[] gb2;

    private final float[] mw1;
    private final float[] mb1;
    private final float[] mw2;
    private final float[] mb2;

    private final float[] pre;
    private final float[] act;
    private final float[] logits;
    private final float[] probs;
    private final float[] delta2;
    private final float[] delta1;

    private final float[] mejorW1;
    private final float[] mejorB1;
    private final float[] mejorW2;
    private final float[] mejorB2;

    public RedNeuronal(int entrada, int ocultas, int salida, long semilla) {
        this.entrada = entrada;
        this.ocultas = ocultas;
        this.salida = salida;
        w1 = new float[ocultas * entrada];
        b1 = new float[ocultas];
        w2 = new float[salida * ocultas];
        b2 = new float[salida];
        gw1 = new float[w1.length];
        gb1 = new float[b1.length];
        gw2 = new float[w2.length];
        gb2 = new float[b2.length];
        mw1 = new float[w1.length];
        mb1 = new float[b1.length];
        mw2 = new float[w2.length];
        mb2 = new float[b2.length];
        pre = new float[ocultas];
        act = new float[ocultas];
        logits = new float[salida];
        probs = new float[salida];
        delta2 = new float[salida];
        delta1 = new float[ocultas];
        mejorW1 = new float[w1.length];
        mejorB1 = new float[b1.length];
        mejorW2 = new float[w2.length];
        mejorB2 = new float[b2.length];

        Random rnd = new Random(semilla);
        double s1 = Math.sqrt(2.0 / entrada);
        double s2 = Math.sqrt(2.0 / ocultas);
        for (int i = 0; i < w1.length; i++) {
            w1[i] = (float) (rnd.nextGaussian() * s1);
        }
        for (int i = 0; i < w2.length; i++) {
            w2[i] = (float) (rnd.nextGaussian() * s2);
        }
    }

    /** Copia los pesos desde un arreglo plano (para cargar un modelo guardado). */
    public void cargarPesos(float[] pesos) {
        int p = 0;
        p = copiar(pesos, p, w1);
        p = copiar(pesos, p, b1);
        p = copiar(pesos, p, w2);
        copiar(pesos, p, b2);
    }

    public float[] volcarPesos() {
        float[] salidaPlana = new float[w1.length + b1.length + w2.length + b2.length];
        int p = 0;
        p = volcar(w1, p, salidaPlana);
        p = volcar(b1, p, salidaPlana);
        p = volcar(w2, p, salidaPlana);
        volcar(b2, p, salidaPlana);
        return salidaPlana;
    }

    private static int copiar(float[] origen, int desde, float[] destino) {
        System.arraycopy(origen, desde, destino, 0, destino.length);
        return desde + destino.length;
    }

    private static int volcar(float[] origen, int desde, float[] destino) {
        System.arraycopy(origen, 0, destino, desde, origen.length);
        return desde + origen.length;
    }

    public void normalizar(byte[] pixeles, float[] destino) {
        for (int i = 0; i < entrada; i++) {
            destino[i] = (pixeles[i] & 0xFF) / 255.0f;
        }
    }

    /** Propagacion hacia adelante; deja las probabilidades en {@link #probabilidades()}. */
    public void adelante(float[] x) {
        for (int h = 0; h < ocultas; h++) {
            float suma = b1[h];
            int base = h * entrada;
            for (int i = 0; i < entrada; i++) {
                suma += w1[base + i] * x[i];
            }
            pre[h] = suma;
            act[h] = suma > 0f ? suma : 0f;
        }
        float max = Float.NEGATIVE_INFINITY;
        for (int o = 0; o < salida; o++) {
            float suma = b2[o];
            int base = o * ocultas;
            for (int h = 0; h < ocultas; h++) {
                suma += w2[base + h] * act[h];
            }
            logits[o] = suma;
            if (suma > max) {
                max = suma;
            }
        }
        float total = 0f;
        for (int o = 0; o < salida; o++) {
            float e = (float) Math.exp(logits[o] - max);
            probs[o] = e;
            total += e;
        }
        for (int o = 0; o < salida; o++) {
            probs[o] /= total;
        }
    }

    public float[] probabilidades() {
        return probs;
    }

    public float[] w1() {
        return w1;
    }

    public float[] b1() {
        return b1;
    }

    public float[] w2() {
        return w2;
    }

    public float[] b2() {
        return b2;
    }

    public static int argmax(float[] valores) {
        int mejor = 0;
        for (int i = 1; i < valores.length; i++) {
            if (valores[i] > valores[mejor]) {
                mejor = i;
            }
        }
        return mejor;
    }

    /** Cuenta aciertos sobre un conjunto. */
    public int aciertos(Mnist.Datos datos) {
        float[] x = new float[entrada];
        int bien = 0;
        for (int i = 0; i < datos.n; i++) {
            normalizar(datos.imagenes[i], x);
            adelante(x);
            if (argmax(probs) == datos.etiquetas[i]) {
                bien++;
            }
        }
        return bien;
    }

    public float precision(Mnist.Datos datos) {
        return datos.n == 0 ? 0f : (float) aciertos(datos) / datos.n;
    }

    public static final class Historia {
        public final int epocas;
        public final float[] perdida;
        public final float[] precisionEntrenamiento;
        public final float[] precisionValidacion;
        public final float[] segundos;
        public float mejorPrecision;

        Historia(int epocas) {
            this.epocas = epocas;
            perdida = new float[epocas];
            precisionEntrenamiento = new float[epocas];
            precisionValidacion = new float[epocas];
            segundos = new float[epocas];
        }
    }

    /**
     * Entrena con mini-lotes. Guarda internamente los pesos de la mejor
     * epoca segun la precision de validacion y los deja activos al terminar.
     */
    public Historia entrenar(Mnist.Datos train, Mnist.Datos validacion, int epocas,
                             int lote, float lrInicial, float l2, float momento,
                             long semilla) {
        Historia h = new Historia(epocas);
        Random rnd = new Random(semilla);
        int[] orden = new int[train.n];
        for (int i = 0; i < orden.length; i++) {
            orden[i] = i;
        }
        float[] x = new float[entrada];
        float lr = lrInicial;
        h.mejorPrecision = -1f;

        for (int ep = 0; ep < epocas; ep++) {
            long t0 = System.nanoTime();
            for (int i = orden.length - 1; i > 0; i--) {
                int j = rnd.nextInt(i + 1);
                int tmp = orden[i];
                orden[i] = orden[j];
                orden[j] = tmp;
            }

            float perdidaTotal = 0f;
            int aciertosTrain = 0;
            for (int inicio = 0; inicio < train.n; inicio += lote) {
                int fin = Math.min(train.n, inicio + lote);
                ceroGradientes();
                for (int k = inicio; k < fin; k++) {
                    int idx = orden[k];
                    int etiqueta = train.etiquetas[idx];
                    normalizar(train.imagenes[idx], x);
                    adelante(x);
                    perdidaTotal += -Math.log(probs[etiqueta] + 1e-9f);
                    if (argmax(probs) == etiqueta) {
                        aciertosTrain++;
                    }
                    acumularGradientes(etiqueta, x);
                }
                actualizar(lr, l2, momento, fin - inicio);
            }

            float precisionTrain = (float) aciertosTrain / train.n;
            float precisionVal = precision(validacion);
            h.perdida[ep] = perdidaTotal / train.n;
            h.precisionEntrenamiento[ep] = precisionTrain;
            h.precisionValidacion[ep] = precisionVal;
            h.segundos[ep] = (System.nanoTime() - t0) / 1_000_000_000f;

            System.out.printf("Epoca %2d/%d | perdida %.4f | train %.2f %% | val %.2f %% | %5.1f s%n",
                    ep + 1, epocas, h.perdida[ep], precisionTrain * 100f,
                    precisionVal * 100f, h.segundos[ep]);

            if (precisionVal > h.mejorPrecision) {
                h.mejorPrecision = precisionVal;
                System.arraycopy(w1, 0, mejorW1, 0, w1.length);
                System.arraycopy(b1, 0, mejorB1, 0, b1.length);
                System.arraycopy(w2, 0, mejorW2, 0, w2.length);
                System.arraycopy(b2, 0, mejorB2, 0, b2.length);
            }
            lr *= 0.92f;
        }

        System.arraycopy(mejorW1, 0, w1, 0, w1.length);
        System.arraycopy(mejorB1, 0, b1, 0, b1.length);
        System.arraycopy(mejorW2, 0, w2, 0, w2.length);
        System.arraycopy(mejorB2, 0, b2, 0, b2.length);
        return h;
    }

    private void ceroGradientes() {
        java.util.Arrays.fill(gw1, 0f);
        java.util.Arrays.fill(gb1, 0f);
        java.util.Arrays.fill(gw2, 0f);
        java.util.Arrays.fill(gb2, 0f);
    }

    private void acumularGradientes(int etiqueta, float[] x) {
        for (int o = 0; o < salida; o++) {
            float d = probs[o] - (o == etiqueta ? 1f : 0f);
            delta2[o] = d;
            gb2[o] += d;
            int base = o * ocultas;
            for (int hh = 0; hh < ocultas; hh++) {
                gw2[base + hh] += d * act[hh];
            }
        }
        for (int hh = 0; hh < ocultas; hh++) {
            if (pre[hh] <= 0f) {
                delta1[hh] = 0f;
                continue;
            }
            float suma = 0f;
            for (int o = 0; o < salida; o++) {
                suma += w2[o * ocultas + hh] * delta2[o];
            }
            delta1[hh] = suma;
        }
        for (int hh = 0; hh < ocultas; hh++) {
            float d = delta1[hh];
            if (d == 0f) {
                continue;
            }
            gb1[hh] += d;
            int base = hh * entrada;
            for (int i = 0; i < entrada; i++) {
                gw1[base + i] += d * x[i];
            }
        }
    }

    private void actualizar(float lr, float l2, float momento, int tamLote) {
        float escala = 1f / Math.max(1, tamLote);
        for (int i = 0; i < w1.length; i++) {
            float g = gw1[i] * escala + l2 * w1[i];
            mw1[i] = momento * mw1[i] - lr * g;
            w1[i] += mw1[i];
        }
        for (int i = 0; i < b1.length; i++) {
            float g = gb1[i] * escala;
            mb1[i] = momento * mb1[i] - lr * g;
            b1[i] += mb1[i];
        }
        for (int i = 0; i < w2.length; i++) {
            float g = gw2[i] * escala + l2 * w2[i];
            mw2[i] = momento * mw2[i] - lr * g;
            w2[i] += mw2[i];
        }
        for (int i = 0; i < b2.length; i++) {
            float g = gb2[i] * escala;
            mb2[i] = momento * mb2[i] - lr * g;
            b2[i] += mb2[i];
        }
    }
}
