// master IN OUT SETTINGS
// SETTINGS is text written by release.py: one name per line, then a value for each part.
// Tone, gentle levelling, loudness per part, soft knee and a look-ahead limiter that sees 4x
// oversampled peaks. Settings cross over smoothly around the join. A record marked as a loop also
// crosses over where its end meets its start.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <string>
#include <vector>
using namespace std;

double LEVELLING[2] = {.25, .25};   // 0 leaves dynamics alone, 1 flattens them
double KNEE[2] = {.62, .62};        // where the soft clip starts, full scale is 1
double CROSS = 6;                   // seconds each side of a join to change settings
double WIDTH = 1.1;                // of the sides above 150 Hz
bool LOOP = false;
double FLOOR = .003;                // power under the average where levelling stops lifting, so fades stay fades
struct Tone { double hz, q, db1, db2; };
vector<Tone> TONE;

const int S = 48000, PAD = 3 * S, LOOK = 240, BLOCK = 480;
typedef vector<float> Signal;

struct Biquad {
  double b0, b1, b2, a1, a2, u = 0, v = 0;
  Biquad(double hz, double q, double db, int pass = 0) {   // pass 1 high, -1 low, 0 bell
    double w = 2 * M_PI * hz / S, al = sin(w) / (2 * q), c = cos(w), A = pow(10, db / 40);
    double a = 1 + (pass ? al : al / A);
    b0 = (1 + al * A) / a; b1 = a1 = -2 * c / a; b2 = (1 - al * A) / a; a2 = (1 - (pass ? al : al / A)) / a;
    if (pass) { b0 = b2 = (1 + pass * c) / 2 / a; b1 = -2 * pass * b0; }
  }
  Biquad(double b0, double b1, double b2, double a1, double a2) : b0(b0), b1(b1), b2(b2), a1(a1), a2(a2) {}
  double operator()(double x) { double y = x * b0 + u; u = b1 * x - a1 * y + v; v = b2 * x - a2 * y; return y; }
};

long N, M, SPLIT;
double blend(long i) {                                     // 0 in I, 1 in II, on the loop
  if (SPLIT >= N) return 0;                                // a single track
  double t = LOOP ? double((i - PAD + N) % N) / S : double(i - PAD) / S, a = double(SPLIT) / S, b = double(N) / S;
  auto up = [](double x) { x = min(1., max(0., x)); return .5 - .5 * cos(M_PI * x); };
  double w = up((t - a + CROSS) / (2 * CROSS));
  if (!LOOP) return w;
  if (t > b - CROSS) w = 1 - up((t - b + CROSS) / (2 * CROSS));
  if (t < CROSS) w = 1 - up((t + CROSS) / (2 * CROSS));
  return w;
}

double knee(double x, double k) {
  double y = fabs(x);
  if (y <= k) return x;
  double r = 1.12 - k, z = (y - k) / r;
  return copysign(k + r * z / sqrt(1 + z * z), x);
}

struct Peaks {                                             // polyphase 4x interpolator
  static const int T = 32;
  float h[3][T];
  Peaks() {
    for (int p = 0; p < 3; p++) {
      double sum = 0;
      for (int i = 0; i < T; i++) {
        double x = i - (T / 2 - 1) - (p + 1) / 4., w = cos(M_PI * x / T);
        h[p][i] = sin(M_PI * x) / (M_PI * x) * w * w;
        sum += h[p][i];
      }
      for (auto& v : h[p]) v /= sum;
    }
  }
  void scan(const Signal& x, Signal& peak) const {         // peak[i] covers sample i up to i + 1
    for (long i = 0; i < M; i++) {
      float m = fabsf(x[i]);
      if (i >= T && i < M - T)
        for (int p = 0; p < 3; p++) {
          float s = 0;
          const float* z = &x[i - (T / 2 - 1)];
          for (int k = 0; k < T; k++) s += z[k] * h[p][k];
          m = max(m, fabsf(s));
        }
      peak[i] = max(peak[i], m);
    }
  }
} peaks;

double loudness(const Signal& l, const Signal& r, long a, long b) {   // BS.1770 with both gates
  vector<double> e((b - a) / 4800, 0);
  for (const Signal* x : {&l, &r}) {
    Biquad f(1.53512485958697, -2.69169618940638, 1.19839281085285, -1.69065929318241, .73248077421585);
    Biquad g(1, -2, 1, -1.99004745483398, .99007225036621);
    for (size_t j = 0; j < e.size(); j++) {
      double s = 0;
      for (int k = 0; k < 4800; k++) { double y = g(f((*x)[a + j * 4800 + k])); s += y * y; }
      e[j] += s / 4800;
    }
  }
  vector<double> w;
  for (size_t j = 0; j + 4 <= e.size(); j++) w.push_back((e[j] + e[j + 1] + e[j + 2] + e[j + 3]) / 4);
  double gate = pow(10, (-70 + .691) / 10), mean = 0;
  for (int pass = 0; pass < 2; pass++) {
    double sum = 0; long n = 0;
    for (double v : w) if (v > gate) sum += v, n++;
    mean = n ? sum / n : 1e-9;
    gate = max(gate, mean * .1);
  }
  return -.691 + 10 * log10(mean);
}

void limit(Signal& l, Signal& r, double ceiling, double& most) {
  Signal g(M, 0.f);
  peaks.scan(l, g); peaks.scan(r, g);
  for (auto& v : g) v = min(1., ceiling / max(1e-9f, v));
  // lowest gain needed within the look-ahead, slow recovery, then two running means as a fade
  Signal low(M);
  vector<long> q(M); long head = 0, tail = 0;
  for (long i = M - 1; i >= 0; i--) {
    while (tail > head && g[q[tail - 1]] >= g[i]) tail--;
    q[tail++] = i;
    while (q[head] > i + LOOK) head++;
    low[i] = g[q[head]];
  }
  double env = 1, fast = 1 - exp(-1 / (.045 * S)), slow = 1 - exp(-1 / (.30 * S)), body = 1;
  for (auto& v : low) {
    body = min(1., body + slow * (min(1., double(v) + .06) - body));   // sustained reduction lets go slowly
    env = min(double(v), env + fast * (min(body + .06, 1.) - env));
    v = env;
  }
  const int H = LOOK / 2;
  for (int pass = 0; pass < 2; pass++) {
    double sum = H; Signal y(M);
    for (long i = 0; i < M; i++) { sum += low[i] - (i >= H ? low[i - H] : 1.f); y[i] = sum / H; }
    low.swap(y);
  }
  most = 1;
  for (long i = 0; i < M; i++) { l[i] *= low[i]; r[i] *= low[i]; most = min(most, double(low[i])); }
}

int main(int argc, char** argv) {
  if (argc < 4) { fprintf(stderr, "master IN OUT SETTINGS\n"); return 2; }
  double target[2] = {-11, -11}, top = pow(10, -1.15 / 20);
  ifstream cfg(argv[3]); string key;
  while (cfg >> key) {
    if (key == "split") cfg >> SPLIT;
    else if (key == "lufs") cfg >> target[0] >> target[1];
    else if (key == "levelling") cfg >> LEVELLING[0] >> LEVELLING[1];
    else if (key == "knee") cfg >> KNEE[0] >> KNEE[1];
    else if (key == "width") cfg >> WIDTH;
    else if (key == "cross") cfg >> CROSS;
    else if (key == "loop") cfg >> LOOP;
    else if (key == "floor") { double d; cfg >> d; FLOOR = pow(10, d / 10); }
    else if (key == "tone") { Tone t; cfg >> t.hz >> t.q >> t.db1 >> t.db2; TONE.push_back(t); }
    else { fprintf(stderr, "unknown setting %s\n", key.c_str()); return 2; }
  }
  FILE* f = fopen(argv[1], "rb");
  if (!f) return 2;
  fseek(f, 0, SEEK_END); N = ftell(f) / 8; rewind(f);
  vector<float> raw(2 * N);
  if (fread(raw.data(), 8, N, f) != size_t(N)) return 2;
  fclose(f);
  M = N + 2 * PAD;
  Signal l(M), r(M), w(M);
  for (long i = 0; i < M; i++) {
    long j = (i - PAD + N) % N; w[i] = blend(i);
    if (LOOP || (i >= PAD && i < PAD + N)) { l[i] = raw[2 * j]; r[i] = raw[2 * j + 1]; }
  }

  // tone: bells for both settings run side by side and cross over with the part
  for (const Tone& t : TONE) for (Signal* x : {&l, &r}) {
    if (t.db1 == 0 && t.db2 == 0) continue;
    Biquad a(t.hz, t.q, t.db1), b(t.hz, t.q, t.db2);
    for (long i = 0; i < M; i++) { double v = (*x)[i], p = a(v), q = b(v); (*x)[i] = p + (q - p) * w[i]; }
  }
  Biquad cl(24, .7, 0, 1), cr(24, .7, 0, 1), wide(150, .7, 0, 1);
  vector<double> power(M / BLOCK + 2, 0);
  for (long i = 0; i < M; i++) {
    double a = cl(l[i]), b = cr(r[i]), m = (a + b) / 2, s = (a - b) / 2;
    s += (WIDTH - 1) * wide(s);
    l[i] = m + s; r[i] = m - s;
    power[i / BLOCK] += (m * m + s * s) / BLOCK;
  }

  // levelling: slow gain riding on power smoothed over about a quarter of a second
  long B = power.size();
  vector<double> gain(B);
  double all = 0;
  for (double p : power) all += p / B;
  for (long j = 0; j < B; j++) {
    double p = 0, n = 0;
    for (long k = max(0L, j - 24); k <= min(B - 1, j + 24); k++) { double c = 25 - labs(k - j); p += c * power[k]; n += c; }
    double c = w[min(M - 1, j * BLOCK)], amount = LEVELLING[0] + (LEVELLING[1] - LEVELLING[0]) * c;
    gain[j] = pow(max(p / n, all * FLOOR) / all, -amount / 2);
  }
  for (long i = 0; i < M; i++) {
    long j = i / BLOCK; double t = double(i % BLOCK) / BLOCK, g = gain[j] * (1 - t) + gain[j + 1] * t;
    l[i] *= g; r[i] *= g;
  }

  // drive each part into the knee and limiter until it measures as asked
  double db[2], now[2], most = 1, tp = 0, ceiling = top;
  db[0] = target[0] - loudness(l, r, PAD, PAD + SPLIT);
  const bool two = SPLIT < N;
  db[1] = two ? target[1] - loudness(l, r, PAD + SPLIT, PAD + N) : db[0];
  Signal x(M), y(M);
  for (int pass = 0; pass < 9; pass++) {
    for (long i = 0; i < M; i++) {
      double g = pow(10, (db[0] + (db[1] - db[0]) * w[i]) / 20), k = KNEE[0] + (KNEE[1] - KNEE[0]) * w[i];
      x[i] = knee(l[i] * g, k); y[i] = knee(r[i] * g, k);
    }
    limit(x, y, ceiling, most);
    Signal pk(M, 0.f);
    peaks.scan(x, pk); peaks.scan(y, pk);
    tp = *max_element(pk.begin() + PAD, pk.end() - PAD);
    now[0] = loudness(x, y, PAD, PAD + SPLIT); now[1] = two ? loudness(x, y, PAD + SPLIT, PAD + N) : target[1];
    double miss[2] = {target[0] - now[0], target[1] - now[1]};
    if (max(fabs(miss[0]), fabs(miss[1])) < .05 && tp <= top * 1.001) break;
    if (tp > top) ceiling *= top / tp * .9995;
    if (pass < 8) for (int p = 0; p < 2; p++) db[p] += min(3., miss[p] * 1.15);
  }
  printf("I %.2f LUFS (%+.1f dB)  ", now[0], db[0]);
  if (two) printf("II %.2f LUFS (%+.1f dB)  ", now[1], db[1]);
  printf("true peak %.2f dB  most limiting %.1f dB\n", 20 * log10(tp), 20 * log10(most));
  for (long i = 0; i < N; i++) { raw[2 * i] = x[PAD + i]; raw[2 * i + 1] = y[PAD + i]; }
  f = fopen(argv[2], "wb");
  if (!f || fwrite(raw.data(), 8, N, f) != size_t(N)) return 2;
  return fclose(f);
}
