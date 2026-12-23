// A room made of delays. The sound is spread over eight channels and smeared by four diffusion steps,
// then circulates in eight long delays. Lows, mids and highs each fade at their own speed, and the
// delays drift a little so the tail never rings on fixed notes.
#include <algorithm>
#include <cmath>
#include <random>
#include <vector>
using namespace std;

const int C = 8;
const double PI = 3.14159265358979;

struct Line {                                              // delay with cubic interpolation
  vector<float> z; int k = 0;
  void size(int n) { z.assign(n + 8, 0.f); }
  void put(float x) { z[k] = x; if (++k == (int)z.size()) k = 0; }
  float at(int i) const { int j = k - 1 - i; if (j < 0) j += z.size(); return z[j]; }
  float at(double d) const {
    int i = int(d); float f = d - i, a = at(i - 1), b = at(i), c = at(i + 1), e = at(i + 2);
    return b + .5f * f * (c - a + f * (2 * a - 5 * b + 4 * c - e + f * (3 * (b - c) + e - a)));
  }
};

static void hadamard(float* v) {
  for (int h = 1; h < C; h *= 2)
    for (int i = 0; i < C; i += 2 * h)
      for (int j = i; j < i + h; j++) { float a = v[j], b = v[j + h]; v[j] = a + b; v[j + h] = a - b; }
  for (int i = 0; i < C; i++) v[i] *= .35355339f;
}

// size 1 is a hall. seconds holds the time to fall 60 dB below 250 Hz, between, and above 4 kHz.
extern "C" void space(const float* in, float* out, int n, int rate, float size, const float* seconds,
                      float early, float drift, int seed) {
  mt19937 R(seed); auto u = [&] { return R() / 4294967296.; };
  const double unit = size * rate;
  Line step[4][C]; int wait[4][C], from[4][C]; float sign[4][C];
  for (int s = 0; s < 4; s++) {
    double span = unit * .018 * (1 << s);
    for (int c = 0; c < C; c++) {
      wait[s][c] = 1 + int(span * (c + u()) / C); step[s][c].size(wait[s][c] + 2); from[s][c] = c; sign[s][c] = u() < .5 ? -1 : 1;
    }
    for (int c = C - 1; c > 0; c--) swap(from[s][c], from[s][int(u() * (c + 1))]);
  }
  Line loop[C]; double len[C], turn[C], speed[C]; float mid[C], low[C], high[C], lz[C] = {}, hz[C] = {};
  const float la = 1 - exp(-2 * PI * 250 / rate), ha = 1 - exp(-2 * PI * 4000 / rate), swing = drift * rate / 48000;
  for (int c = 0; c < C; c++) {
    len[c] = unit * .083 * pow(2., (c + .7 * u()) / C) + swing + 2; loop[c].size(int(len[c] + swing) + 4);
    auto g = [&](float t) { return float(pow(10., -3 * len[c] / rate / t)); };
    low[c] = g(seconds[0]); mid[c] = g(seconds[1]); high[c] = g(seconds[2]);
    turn[c] = u(); speed[c] = (.11 + .62 * u()) / rate;
  }
  for (int i = 0; i < n; i++) {
    float v[C], w[C], l = in[2 * i], r = in[2 * i + 1], a = 0, b = 0;
    for (int c = 0; c < C; c++) v[c] = .5f * (c & 1 ? r : l);
    for (int s = 0; s < 4; s++) {
      for (int c = 0; c < C; c++) { step[s][c].put(v[c]); w[c] = step[s][c].at(wait[s][c]); }
      for (int c = 0; c < C; c++) v[c] = w[from[s][c]] * sign[s][c];
      hadamard(v);
      if (s == 1) for (int c = 0; c < C; c++) (c & 1 ? b : a) += early * v[c];
    }
    float sum = 0;
    for (int c = 0; c < C; c++) {
      double d = len[c] + swing * sin(2 * PI * (turn[c] + speed[c] * i));
      float x = loop[c].at(d);
      lz[c] += la * (x - lz[c]); hz[c] += ha * (x - hz[c]);
      w[c] = low[c] * lz[c] + mid[c] * (hz[c] - lz[c]) + high[c] * (x - hz[c]); sum += w[c];
    }
    for (int c = 0; c < C; c++) {
      loop[c].put(v[c] + w[c] - sum * .25f);                // Householder mix
      (c & 1 ? b : a) += w[c] + .5f * early * v[c];
    }
    out[2 * i] = a; out[2 * i + 1] = b;
  }
}
