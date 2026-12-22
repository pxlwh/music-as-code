// Sound kernels for voices.py: detuned oscillators into a filter (4x oversampled), harmonics that
// follow a phase, struck or bowed resonators, and a filter whose cutoff can move every sample.
#include <math.h>
#include <vector>
using namespace std;
const int HOP = 64, OS = 4, TAPS = 96;
struct Svf {
    double a = 0, b = 0, lp, bp, hp;
    void step(double x, double g, double k) {
        double d = 1 / (1 + g * (g + k));
        bp = (a + g * (x - b)) * d; lp = b + g * bp; hp = x - k * bp - lp;
        a = 2 * bp - a; b = 2 * lp - b;
    }
};
static double tame(double fc, double fs) { return tan(M_PI * fmin(fmax(fc, 16.), fs * .45) / fs); }
static double blep(double p, double d) {
    if (p < d) { p /= d; return p + p - p * p - 1; }
    if (p > 1 - d) { p = (p - 1) / d; return p * p + p + p + 1; }
    return 0;
}
static double saw(double p, double d) { p -= floor(p); return 2 * p - 1 - blep(p, d); }

// type 0 saw, 1 pulse, 2 sine. ratio[K][blocks]; f, width, fc, damp, drive per output sample.
extern "C" void synth(float *out, int n, int K, const double *f, const float *ratio, const float *left,
                      const float *right, const float *phase, const int *type, const float *width,
                      const float *fc, const float *damp, const float *drive) {
    static vector<double> fir;
    if (fir.empty()) {
        double sum = 0, c = (TAPS - 1) / 2.;
        for (int i = 0; i < TAPS; i++) {
            double x = i - c, w = .35875 - .48829 * cos(2 * M_PI * i / (TAPS - 1)) + .14128 * cos(4 * M_PI * i / (TAPS - 1)) - .01168 * cos(6 * M_PI * i / (TAPS - 1));
            fir.push_back(sin(2 * M_PI * .118 * x) / (M_PI * x) * w); sum += fir.back();
        }
        for (auto &v : fir) v /= sum;
    }
    int nb = n / HOP + 2, N = n * OS;
    vector<double> p(phase, phase + K);
    vector<double> hi((N + TAPS) * 2, 0.);
    Svf one[2], two[2];
    for (int i = 0; i < n; i++) {
        int b = i / HOP; double w = (i % HOP) / double(HOP), g = tame(fc[i], 48000. * OS), wide = tame(2 * fc[i], 48000. * OS), k = damp[i];
        double f1 = i + 1 < n ? f[i + 1] : f[i];
        for (int o = 0; o < OS; o++) {
            double x[2] = {0, 0}, f0 = f[i] + (f1 - f[i]) * o / OS;
            for (int j = 0; j < K; j++) {
                const float *c = ratio + j * nb;
                double d = f0 * (c[b] * (1 - w) + c[b + 1] * w) / (48000. * OS);
                p[j] += d; if (p[j] >= 1) p[j] -= 1;
                double s = type[j] == 0 ? saw(p[j], d) : type[j] == 1 ? saw(p[j], d) - saw(p[j] + width[i], d) : sin(2 * M_PI * p[j]);
                x[0] += s * left[j]; x[1] += s * right[j];
            }
            for (int c = 0; c < 2; c++) {
                one[c].step(tanh(x[c] * drive[i]), wide, 1.6); two[c].step(one[c].lp, g, k);
                hi[(TAPS + i * OS + o) * 2 + c] = two[c].lp;
            }
        }
    }
    int lag = TAPS / 2;
    for (int i = 0; i < n; i++) for (int c = 0; c < 2; c++) {
        double s = 0;
        for (int j = 0; j < TAPS; j++) { int q = TAPS + i * OS + lag - j; if (q < N + TAPS) s += fir[j] * hi[q * 2 + c]; }
        out[i * 2 + c] = s;
    }
}

// Adds sum over h of amp[h](t) sin(2 pi (h+1) p + offset[h]) to out.
extern "C" void harm(float *out, int n, int H, const double *p, const float *amp, const float *offset, float gl, float gr) {
    int nb = n / HOP + 2; float u[HOP], y[HOP];
    for (int b = 0; b * HOP < n; b++) {
        int s = b * HOP, m = min(HOP, n - s);
        for (int i = 0; i < HOP; i++) y[i] = 0;
        for (int h = 0; h < H; h++) {
            float a = amp[h * nb + b], d = (amp[h * nb + b + 1] - a) / HOP;
            if (a == 0 && d == 0) continue;
            for (int i = 0; i < m; i++) { double q = p[s + i] * (h + 1) + offset[h]; u[i] = (q - floor(q)) * 2 * M_PI; }
            for (int i = 0; i < m; i++) y[i] += (a + d * i) * sinf(u[i]);
        }
        for (int i = 0; i < m; i++) { out[(s + i) * 2] += y[i] * gl; out[(s + i) * 2 + 1] += y[i] * gr; }
    }
}

// Resonators excited by x. rt is the time to fall 60 dB.
extern "C" void bank(const float *x, float *out, int n, int K, const double *f, const double *rt, const double *gl, const double *gr) {
    vector<double> c(K), d(K), g(K), a(K, 0.), b(K, 0.);
    for (int k = 0; k < K; k++) {
        double r = pow(.001, 1 / (rt[k] * 48000)), w = 2 * M_PI * f[k] / 48000;
        c[k] = 2 * r * cos(w); d[k] = -r * r; g[k] = sin(w);
    }
    for (int i = 0; i < n; i++) {
        double l = 0, r = 0, e = x[i];
        for (int k = 0; k < K; k++) {
            double y = c[k] * a[k] + d[k] * b[k] + g[k] * e;
            b[k] = a[k]; a[k] = y; l += y * gl[k]; r += y * gr[k];
        }
        out[i * 2] += l; out[i * 2 + 1] += r;
    }
}

// mode 0 low, 1 band (unity at the peak), 2 high. In place, 1 or 2 channels.
extern "C" void svf(float *x, int n, int ch, const float *fc, float k, int mode) {
    for (int c = 0; c < ch; c++) {
        Svf s;
        for (int i = 0; i < n; i++) {
            s.step(x[i * ch + c], tame(fc[i], 48000), k);
            x[i * ch + c] = mode == 0 ? s.lp : mode == 1 ? k * s.bp : s.hp;
        }
    }
}

// Allpass on each side of a stereo signal: blurs an attack in time and leaves the level of a held tone alone.
extern "C" void diffuse(float *x, int n, int dl, int dr, float g) {
    for (int c = 0; c < 2; c++) {
        int d = c ? dr : dl; vector<float> z(d, 0.f);
        for (int i = 0, k = 0; i < n; i++, k = k + 1 == d ? 0 : k + 1) {
            float v = x[i * 2 + c] + g * z[k], y = z[k] - g * v;
            z[k] = v; x[i * 2 + c] = y;
        }
    }
}
