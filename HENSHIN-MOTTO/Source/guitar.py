"""The guitars of CONTINUE?: one string (or a few) played as one performance, then one amp and one cabinet over all of it.

    from guitar import riff, glitch, echo
    x = riff([(0, 76, 1), (1, 79, 1), (2, 83, 1, "tap"), (3, 79, 1), (4, 81, 4, "slide ~")], "lead")     # (sixteenth, midi, sixteenths[, how[, vel]])
    x = glitch(x, [(4, 2, "stutter", .5), (6, 2, "stop")])                                               # (sixteenth, sixteenths, kind[, amount])
    x = echo(x, .2)

Sample 0 is sixteenth 0. Everything is float32 stereo at 48 kHz.

how: words with spaces between. Leave it out and the hand decides: pick after a gap or on a repeated note, hammer going up,
tap on a jump of more than 5 up, pull going down.
  attack   pick  hammer  pull  tap  mute (palm)  dead (only the click)  harm:4 (squeal or flageolet: only every 4th partial)
  pitch    slide (from the note before; slide:-5 from 5 below)  bend:2 (pushed up into the note from 2 below; bend:-1 let down into it)
           dive:-12 (the bar drops it over the second half)  ~ (wide vibrato)  flat (none; else notes over .3 s get a little)
  >        accent
midi may be a tuple: those strings go through the same amp together, as (28, 35, 40) for a power chord.
"""
import ctypes as ct, os, subprocess as sp, sys, tempfile
from functools import lru_cache
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "engine")); sys.dont_write_bytecode = True
import numpy as np
from scipy import signal as ss
from voices import S, ease, hp, hz, lp

OS = 4; FS = S * OS; HOP = 96; CR = FS / HOP                          # the string and amp run at 192 kHz; the hand moves 2000 times a second

CODE = r"""
#include <math.h>
#include <vector>
using namespace std;
static const int M = 1 << 14; static const double PI = M_PI;
struct Clip {                                                           // tanh by its integral, so steep corners fold back far less
    double x1 = 0, F1 = 0;
    static double F(double x) { double a = fabs(x); return a + log1p(exp(-2 * a)) - .6931471805599453; }
    double operator()(double x) { double f = F(x), d = x - x1, y = fabs(d) > 1e-3 ? (f - F1) / d : tanh(.5 * (x + x1)); x1 = x; F1 = f; return y; }
};
struct One { double a, z = 0; One(double f, double fs) : a(1 - exp(-2 * PI * f / fs)) {} double lo(double x) { return z += a * (x - z); } double hi(double x) { return x - lo(x); } };
struct Peak {
    double b0, b1, b2, a1, a2, p = 0, q = 0;
    Peak(double f, double Q, double db, double fs) { double A = pow(10, db / 40), w = 2 * PI * f / fs, al = sin(w) / 2 / Q, n = 1 + al / A; b0 = (1 + al * A) / n; b1 = -2 * cos(w) / n; b2 = (1 - al * A) / n; a1 = b1; a2 = (1 - al / A) / n; }
    double operator()(double x) { double y = b0 * x + p; p = b1 * x - a1 * y + q; q = b2 * x - a2 * y; return y; }
};
struct Loop { vector<float> buf = vector<float>(M, 0.f); double s = 0, x1 = 0, y1 = 0, x2 = 0, y2 = 0, L = 0, sc = 1; };
static double pole(double r2, double c) { if (r2 > .9999999) return 0; double u = 1 - r2 * c, v = 1 - r2; return (u - sqrt(fmax(0., u * u - v * v))) / v; }

// f Hz, t1 and t4 seconds to fall 60 dB at the note and at 4 kHz, kill dB per second off the whole string at once, snap: jump to the new length,
// pick: where the magnet is along the string. exc goes into the string, air straight to the magnet.
// amp: hp, mid f, mid dB, gain, bias, coupling hp, lp, gain, lp, sag, power, feedback
extern "C" void play(int n, int K, int hop, double fs, const double *f, const double *t1, const double *t4, const double *kill, const double *snap,
                     const double *mag, const float *exc, const float *air, const double *A, float *dry, float *out) {
    int nb = n / hop + 2; vector<Loop> S(2 * K); vector<double> goal(2 * K), step(2 * K), g(2 * K), a(2 * K), ap(K), fall(K);
    One h1(A[0], fs), h2(A[5], fs), l1(A[6], fs), l2(A[8], fs), dc(12, fs), dc2(25, fs), env(30, fs), fl(700, fs), fh(200, fs); Peak mid(A[1], .7, A[2], fs); Clip c1, c2, c3;
    c1.x1 = A[4]; c1.F1 = Clip::F(A[4]); double b1 = tanh(A[4]), fb = 0; int D = int(.0061 * fs), dw = 0; vector<double> room(D, 0.);
    for (int i = 0; i < n; i++) {
        if (i % hop == 0) for (int k = 0; k < K; k++) {
            int b = i / hop; const int j = k * nb + b; fall[k] = pow(10, -kill[j] / 20 / fs);
            for (int z = 0; z < 2; z++) {
                Loop &s = S[2 * k + z]; double fr = f[j + 1] * (z ? 1.0004 : .9998), w = 2 * PI * fr / fs, slow = z ? .72 : 1; int q = 2 * k + z;
                double gn = pow(10, -3 / (fr * t1[j] * slow)), g4 = pow(10, -3 / (fr * t4[j] * slow)), r = fmin(1., g4 / gn);
                a[q] = fr < 3500 ? pole(r * r, cos(2 * PI * 4000 / fs)) : 0; g[q] = fmin(gn / ((1 - a[q]) / sqrt(1 + a[q] * a[q] - 2 * a[q] * cos(w))), .99999);
                ap[k] = -(.7 + .25 * fmin(1., fmax(0., 1 - log2(fr / 41) / 2.6)));
                double pd = atan2(a[q] * sin(w), 1 - a[q] * cos(w)) / w, pa = 2 * atan((1 - ap[k]) / (1 + ap[k]) * tan(w / 2)) / w;
                goal[q] = fs / fr - pd - 2 * pa; if (snap[j] > 0 || s.L == 0) s.L = goal[q];
                step[q] = fmin(.85, fmax(-2.5, (goal[q] - s.L) / hop));
                if (s.sc < 1e-5) { for (auto &v : s.buf) v *= s.sc; s.sc = 1; }
            }
        }
        double x = air[i], w = (i % hop) / double(hop); int b = i / hop, p = i & (M - 1);
        for (int k = 0; k < K; k++) {
            double m = mag[k * nb + b] * (1 - w) + mag[k * nb + b + 1] * w, e = exc[k * n + i];
            for (int z = 0; z < 2; z++) {
                int q = 2 * k + z; Loop &s = S[q]; s.L += step[q]; s.sc *= fall[k];
                double r = i - s.L + 4 * M; int j = int(r); double u = r - j, um = u + 1, u1 = u - 1, u2 = u - 2;
                double y = -u * u1 * u2 / 6 * s.buf[(j - 1) & (M - 1)] + um * u1 * u2 / 2 * s.buf[j & (M - 1)] - um * u * u2 / 2 * s.buf[(j + 1) & (M - 1)] + um * u * u1 / 6 * s.buf[(j + 2) & (M - 1)];
                s.s = y * s.sc * (1 - a[q]) + a[q] * s.s; y = s.s * g[q];
                double c = ap[k], v = c * y + s.x1 - c * s.y1; s.x1 = y; s.y1 = v; y = c * v + s.x2 - c * s.y2; s.x2 = v; s.y2 = y;
                y += e * (z ? .28 : .72) + fb * .5; s.buf[p] = y / s.sc;
                r = i - m * s.L + 4 * M; j = int(r); u = r - j; x += y - .85 * s.sc * ((1 - u) * s.buf[j & (M - 1)] + u * s.buf[(j + 1) & (M - 1)]);
            }
        }
        x = dc.hi(x); x += .12 * x * x; dry[i] = x;                     // a magnet pulls harder up close
        x = mid(h1.hi(x)); x = l1.lo(h2.hi(c1(A[3] * x + A[4]) - b1));
        x = l2.lo(c2(A[7] * x)); double e = env.lo(fabs(x)); x = dc2.hi(c3(A[10] * x / (1 + A[9] * e)) * 1.6 / (1 + .8 * A[9] * e));    // the supply sags under a held note, so an attack stands above it
        out[i] = x; fb = A[11] * fh.hi(fl.lo(room[dw])); room[dw] = x; dw = dw + 1 == D ? 0 : dw + 1;    // the speaker shakes the string a little
    }
}
"""


@lru_cache(None)
def _lib():
    with tempfile.TemporaryDirectory() as d:                             # gone again once it is loaded
        c, so = Path(d) / "g.cpp", Path(d) / "g.so"; c.write_text(CODE); sp.check_call(["g++", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", str(c), "-o", str(so)]); L = ct.CDLL(str(so))
    F, D = (np.ctypeslib.ndpointer(t, flags="C") for t in ("f4", "f8")); L.play.argtypes = [ct.c_int] * 3 + [ct.c_double] + [D] * 6 + [F, F, D, F, F]; L.play.restype = None; return L


# ---- the amp and the speaker
#             hp  mid     dB  gain bias hp  lp    gain lp   sag power feedback
AMP = dict(lead=[140, 700, 6, 4.5, .35, 60, 8500, 3.2, 9500, 1.3, 1.9, .0002],
           low=[125, 780, 6, 24, .3, 45, 8000, 6, 9000, .25, 1.7, 0.],
           clean=[60, 700, -2, 1.1, .25, 20, 9000, .9, 12000, .15, .9, 0.])
CAB = dict(lead=[(50, -26), (80, -10), (115, 0), (180, 0), (420, -4), (800, -1), (1500, 2), (2400, 5), (3300, 5), (4300, 1), (5200, -7), (6500, -20), (9000, -38), (14000, -60), (24000, -80)],
           low=[(36, -16), (60, -3), (88, 4), (125, 4), (200, 0), (420, -6), (800, -4), (1500, 1), (2400, 5), (3400, 5), (4600, 0), (5400, -8), (6800, -21), (9000, -38), (14000, -60), (24000, -80)],
           clean=[(50, -20), (90, -4), (140, 0), (260, 0), (500, -3), (1000, -1), (2000, 2), (3500, 5), (5200, 4), (7000, -2), (9000, -12), (12000, -30), (24000, -70)])
LEVEL = dict(lead=.21, low=.1, clean=.56)


@lru_cache(None)
def cab(tone, side):
    """A speaker in a box as an impulse: a drawn curve, the ragged ripple a real cone and microphone add, no delay of its own."""
    N = 1 << 14; f = np.fft.rfftfreq(N, 1 / S); p = np.array(CAB[tone], float); db = np.interp(np.log(np.maximum(f, 20)), np.log(p[:, 0]), p[:, 1])
    db = np.convolve(np.pad(db, 12, "edge"), np.hanning(25) / np.hanning(25).sum(), "valid")
    for seed, much in ((3, 1.), (10 + side, .8)):                         # what both microphones hear, then what only this one does
        R = np.random.default_rng(seed); x = np.log2(np.maximum(f, 20) / 20)
        for rate in (2.1, 4.3, 7.7, 12.): db = db + much * R.uniform(.6, 1.3) * np.sin(2 * np.pi * (rate * R.uniform(.9, 1.1) * x + R.random())) * np.clip((f - 150) / 500, 0, 1)
    c = np.fft.irfft(db * np.log(10) / 20, N); c[1:N // 2] *= 2; c[N // 2 + 1:] = 0; h = np.fft.irfft(np.exp(np.fft.rfft(c)), N)[:3000]; h[-1000:] *= np.linspace(1, 0, 1000) ** 2
    R = np.random.default_rng(50 + side); t = [int(S * z) for z in np.sort(R.uniform(.004, .022, 5))]; y = np.zeros(3000 + t[-1]); y[:3000] = h; q = lp(h, 3000, 1)
    for i in t: y[i:i + 3000] += q * R.choice([-1, 1]) * .07                 # the floor and the wall
    return y


# ---- the hand
OPEN = dict(lead=(40, 45, 50, 55, 59, 64), clean=(40, 45, 50, 55, 59, 64), low=(28, 35, 40, 45, 50, 55))
def words(how):
    w = {}
    for q in (how or "").split(): k, _, v = q.partition(":"); w[k] = float(v) if v else None
    bad = set(w) - {"pick", "hammer", "pull", "tap", "mute", "dead", "harm", "slide", "bend", "dive", "~", "flat", ">"}
    if bad: raise ValueError(f"unknown guitar word {bad}")
    return w


#             how hard, where along the string, how sharp the edge is (Hz), its noise
TOUCH = dict(pick=(1.3, .11, 11000, 2.), mute=(1.3, .07, 9000, 2.), dead=(.9, .09, 5000, 1.6), hammer=(1.2, .05, 2600, .35), tap=(1.1, .06, 4500, .9), pull=(.6, .16, 3800, .3))
def pluck(f, kind, v, R, harm, up):
    """What goes into the string: a kink that runs round it once, sharper for a pick than for a finger. Harder is also brighter."""
    hard, at, edge, _ = TOUCH[kind]; L = FS / f; k = int(harm or 1); L = L / k; at = min(.4, at * R.uniform(.88, 1.12) * (1.15 if up else 1) * (f / 220) ** .25); n = max(8, round(L))
    x = np.where(np.arange(n) < at * n, 1., -at / (1 - at)); x = np.tile(x - x.mean(), k); w = max(4, int(FS / (edge * (.35 + .65 * v)))); w = min(w, int(.5 * L))
    h = np.hanning(w + 2)[1:-1]; x = np.convolve(np.r_[x, np.zeros(w)], h / h.sum()); return x * hard * v * .8 * (f / 220) ** -.45


def perform(notes, tone, step, R, loose, ring, total):
    """Turn notes into what each string does: its pitch, how it is damped, what hits it."""
    opens = OPEN[tone]; nc = int(total * CR) + 3; n = (nc - 2) * HOP; chord = max([len(m) if isinstance(m, tuple) else 1 for _, m, *_ in notes]); K = 6 if ring else chord
    lanes = [[] for _ in range(K)]; busy = [-9.] * K; was = None
    for a, m, d, how, v in notes:
        w = words(how); ms = m if isinstance(m, tuple) else (m,); t = max(0., a * step + R.normal(0, loose / 1000) + .001)
        for j, q in enumerate(sorted(ms)):
            if ring:
                can = [k for k in range(6) if q - opens[k] >= -1e-6 and q - opens[k] < 24] or [0]; free = [k for k in can if busy[k] < t]; k = max(free) if free else min(can, key=lambda z: busy[z]); busy[k] = t + (d + ring) * step
            else: k = j
            lanes[k].append((t + j * R.uniform(.0015, .003), float(q), d * step, w, v))
    f = np.zeros((K, nc)); T1 = np.full((K, nc), 5.); T4 = np.full((K, nc), 1.); kill = np.zeros((K, nc)); snap = np.zeros((K, nc)); mag = np.zeros((K, nc)); exc = np.zeros((K, n), "f4"); air = np.zeros(n, "f4"); tc = np.arange(nc) / CR; log = []
    def add(z, at, x, g=1.): i = max(0, round(at * FS)); x = x[:max(0, n - i)]; z[i:i + len(x)] += (x * g).astype("f4")
    def rub(sec, lo, hi, decay): m = int(sec * FS); x = R.standard_normal(m); x = ss.sosfilt(ss.butter(1, (lo, hi), "bandpass", fs=FS, output="sos"), x); return x / (x.std() + 1e-9) * np.exp(-np.arange(m) / FS / decay) * np.minimum(1, np.arange(m)[::-1] / (.1 * m))
    for k, lane in enumerate(lanes):
        lane.sort(key=lambda z: z[0]); p = np.full(nc, lane[0][1] if lane else 40.); prev = None; string = None; q0 = None
        for i, (t, m, d, w, v) in enumerate(lane):
            nxt = lane[i + 1][0] if i + 1 < len(lane) else 1e9; c0 = int(t * CR); end = min(t + d + (ring or 0) * step, nxt); c1 = min(nc, int(nxt * CR)) if nxt < 1e8 else nc; join = prev is not None and t - prev[1] < .35 * step + .006
            kind = next((z for z in ("mute", "dead", "pick", "hammer", "pull", "tap") if z in w), None)
            if kind is None: kind = "pick" if not join or prev[0] == m or "harm" in w or prev[2] in ("mute", "dead") else "tap" if m - prev[0] > 5 else "hammer" if m > prev[0] else "pull"
            if "slide" in w and w["slide"] is None and join and "pick" not in w: kind = "slide"
            picked = kind in ("pick", "mute", "dead"); v = float(np.clip(v * (1.2 if ">" in w else 1) * R.normal(1, .04), .1, 1.2))
            if picked or string is None: string = min((o for o in opens if m - o >= 0), key=lambda o: abs(m - o - (12 if tone == "lead" else 5)), default=opens[0])
            # pitch
            x = tc[c0:c1] - t; y = np.full(len(x), m + R.normal(0, .015)); from_ = None; low = np.clip((52 - m) / 24, 0, 1)
            if "slide" in w: from_ = m + w["slide"] if w["slide"] is not None else prev[0] if join else m - 3.; took = min(.03 + .011 * abs(m - from_), .5 * d)
            if from_ is not None and from_ != m:
                go = np.clip(x / took, 0, 1) ** .9 * abs(m - from_); fret = np.floor(go) + ease((go % 1) / .55); y += np.sign(m - from_) * (.3 * go + .7 * fret - abs(m - from_))          # the frets make it a fast ladder
                add(air, t, rub(took, 1200, 5000, 9.) * np.hanning(int(took * FS)) ** .5, .02)
            if "bend" in w: up = w["bend"] or 2.; took = min(.2, .5 * d); y -= up * (1 - ease((x - .12 * took) / (.88 * took))); from_ = m - up
            if "dive" in w: y += (w["dive"] or -12.) * np.clip((x - .4 * d) / (.6 * d), 0, 1.) ** 1.5
            wide = .42 if "~" in w else 0 if "flat" in w or not tone == "lead" or d < .3 else .2
            if wide: s = .1 + .12 * min(d, 1); rate = R.uniform(5.2, 5.9); y += wide * ease((x - s) / .22) * np.sin(2 * np.pi * rate * (x - s) + .5 * np.sin(1.7 * x + 6 * R.random()))
            if picked: y += (.08 + .3 * low) * v * np.exp(-x / .035) * (1.5 if kind == "mute" else 1)                                       # a hard pick stretches it sharp for a moment
            if len(y): p[c0:c1] = y
            # damping
            r = (6.5, 3., 7.)[("lead", "low", "clean").index(tone)] * (110 / float(hz(m))) ** .25; h = dict(lead=.6, low=.6, clean=1.8)[tone]
            if kind == "mute": r, h = .34 - .1 * (1 - low), .045
            if kind == "dead": r, h = .035, .02
            T1[k, c0:c1] = r; T4[k, c0:c1] = min(h, r)
            if picked: cp = max(0, c0 - 14); kill[k, cp:c0] = 60 / (14 / CR) if prev else 0; snap[k, c0 - 1 if c0 else 0] = 1                         # the pick lands on the string and stops it dead
            elif kind != "slide": kill[k, c0:c0 + 4] = 2.5 / (4 / CR)
            if nxt - end > .012: e = int(end * CR); kill[k, e:max(e, c1 - 6)] = 900 if tone == "low" else 700 if tone == "lead" else 260             # a finger lies down on it
            # what hits it
            if kind != "slide":
                fr = float(hz(p[c0] if picked else m)); add(exc[k], t, pluck(fr, kind, v, R, w.get("harm"), i % 2)); z = TOUCH[kind][3]; add(exc[k], t, rub(.004, 1500, 9000, .0008), .05 * z * v); add(air, t - .0015 if picked else t, rub(.006, 1800, 7000, .0012), .1 * z * v)
                if kind in ("tap", "hammer"): add(air, t, rub(.012, 200, 900, .003), .03 * v)
            c = np.clip(dict(lead=.12, low=.06, clean=.1)[tone] * 2 ** ((p[c0:c1] - string) / 12), .02, .45); mag[k, c0:c1] = c; q0 = q0 or c0
            prev = (m if "dive" not in w else p[min(c1, nc) - 1], t + d, kind); log.append((round(t, 4), m, kind))
        if lane: mag[k, :q0 + 1] = mag[k, q0 + 1]
        slow = np.interp(tc, np.arange(0, total + 1, .3), R.normal(0, .012, len(np.arange(0, total + 1, .3)))); f[k] = hz(p + slow)
        g = np.hanning(5); f[k] = np.where(snap[k] + np.roll(snap[k], 1) + np.roll(snap[k], -1) + np.roll(snap[k], 2) > 0, f[k], np.convolve(np.pad(f[k], 2, "edge"), g / g.sum(), "valid"))
    air += (R.standard_normal(n) * .00003).astype("f4"); return n, K, f, T1, T4, kill, snap, mag, exc, air, log


def take(notes, tone, step, R, loose, ring, total, drive, stage="amp"):
    n, K, f, T1, T4, kill, snap, mag, exc, air, log = perform(notes, tone, step, R, loose, ring, total); A = np.array(AMP[tone], float); A[3] *= drive; dry, out = np.zeros(n, "f4"), np.zeros(n, "f4")
    _lib().play(n, K, HOP, FS, *(np.ascontiguousarray(z, "f8") for z in (f, T1, T4, kill, snap, mag)), exc, air, A, dry, out); return ss.resample_poly(out if stage == "amp" else dry, 1, OS), log


def chorus(x):
    i = np.arange(len(x)); t = i / S; w = lambda a, r, ms, dep: np.interp(i - S / 1000 * (ms + dep * np.sin(2 * np.pi * (r * t + a))), i, x, left=0)
    return np.stack([.75 * x + .5 * w(0, .62, 9, 2.1) + .25 * w(.3, .97, 14, 1.4), .75 * x + .5 * w(.5, .62, 10, 2.1) + .25 * w(.8, .97, 15, 1.4)], 1)


def riff(notes, tone="lead", bpm=150, seed=0, double=None, drive=1., loose=1.2, ring=None, tail=.35):
    """notes: [(sixteenth, midi or tuple, sixteenths[, how[, vel 0..1]])]. tone: lead, low, clean. double: play it twice, one each side (low does).
    drive: more or less gain. loose: ms of human timing. ring: sixteenths each note rings on over the next on its own string (clean does, 6)."""
    step = 60 / bpm / 4; notes = sorted([(a, m, d, h or "", v) for a, m, d, h, v in ((*q, *("", .85)[len(q) - 3:]) for q in notes)], key=lambda q: q[0])
    ring = (6 if tone == "clean" else 0) if ring is None else ring; double = tone == "low" if double is None else double; total = max(a + d for a, _, d, *_ in notes) * step + ring * step + tail; out = 0
    for side in ((0, 1) if double else (None,)):
        x, log = take(notes, tone, step, np.random.default_rng([seed, side or 0]), loose * (2 if side else 1), ring, total, drive * (.85 if side else 1.)); x = x.astype("f8")
        if tone == "clean": y = chorus(ss.oaconvolve(x, cab(tone, 0))[:len(x)])
        else: y = np.stack([ss.oaconvolve(x, cab(tone, c))[:len(x)] for c in (0, 1)], 1)
        out = out + (y if side is None else y * ((1., .22) if side == 0 else (.22, 1.)))
    w = int(.03 * S); out[-w:] *= np.linspace(1, 0, w)[:, None]; return (hp(out, 32 if tone == "low" else 70) * LEVEL[tone]).astype("f4")


# ---- the edit

def _read(x, at):
    """x at fractional places, smooth between samples."""
    at = np.clip(at, 0, len(x) - 1); i = at.astype(int); u = (at - i)[:, None]; g = lambda k: x[np.clip(i + k, 0, len(x) - 1)]; a, b, c, d = g(-1), g(0), g(1), g(2)
    return b + .5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)))


def glitch(x, edits, bpm=150, ms=2.):
    """edits: [(sixteenth, sixteenths, kind[, amount])], done in order, so a later one can cut an earlier one again. The joins cross over in the
    `ms` before each cut, so the attack that sits on the grid stays whole.
      stutter  repeat the first `amount` sixteenths (.5)         stop   tape stop; amount is how early it sags (1). At the end of a phrase run it past the last note
      back     play it backwards                                 jump   up or down by `amount` semitones, each sixteenth in place (12)
      gate     `amount` open and shut per sixteenth (2)          order  sixteenths in another order, amount a tuple like (0, 2, 1, 2)
      hole     silence"""
    U = 60 / bpm / 4 * S; x = np.asarray(x, "f4").copy(); w = int(ms * S / 1000); up = ease(np.arange(w) / w)[:, None]
    for a, n, kind, *q in edits:
        i, j = round(a * U), min(len(x), round((a + n) * U)); src = np.concatenate([np.zeros((w, 2), "f4"), x, np.zeros((w, 2), "f4")]); N = j - i
        if N <= 2 * w: continue
        def lay(cuts):                                                      # (start in the slice, places to read from there on)
            y = np.zeros((N + w, 2)); y[:w] = src[i:i + w]                    # y starts w before the cut
            for b, at, g in cuts:
                e = min(N, b + len(at) - w); z = _read(src, at[:e - b + w] + w) * (g[:e - b + w, None] if g is not None else 1); z[:w] = z[:w] * up + y[b:b + w] * (1 - up); y[b:e + w] = z
            return y
        k = np.arange(-w, N + 0.); p = q[0] if q else None
        if kind == "stutter": L = max(3 * w, round((p or .5) * U)); y = lay([(b, i + np.arange(-w, L + 0.), None) for b in range(0, N, L)])
        elif kind == "stop": v = np.clip(1 - np.maximum(k, 0) / N, 0, 1) ** (.8 * (p or 1)); at = i - w + np.r_[0, np.cumsum(v)[:-1]]; y = lay([(0, at, np.minimum(1, v / .15) ** 1.5)])
        elif kind == "back": y = lay([(0, j - 1 - k, None)])
        elif kind == "jump":
            r = 2 ** ((12 if p is None else p) / 12); c = int(np.ceil(r - 1e-9)); L = U / c                      # faster means less tape per sixteenth, so it goes round c times
            y = lay([(round(b * L), i + int(b // c) * U + r * np.arange(-w, round(L) + 1.), None) for b in range(int(np.ceil(N / L - 1e-3)))])
        elif kind == "gate": u = (np.maximum(k, 0) * (p or 2) / U) % 1; T = U / (p or 2); y = src[i:j + w] * (ease(np.minimum(1, (k < w) + u * T / w)) * ease((.55 - u) * T / w + 1) * (k > -w - 1))[:, None]
        elif kind == "order": y = lay([(round(c * U), i + p[c % len(p)] * U + np.arange(-w, round(U) + 1.), None) for c in range(int(np.ceil(N / U - 1e-6)))])
        elif kind == "hole": y = lay([(0, k, np.zeros(N + w))])
        else: raise ValueError(f"unknown edit {kind}")
        s = max(0, i - w); x[s:j] = y[s - i + w:]
        x[j - w:j] = x[j - w:j] * (1 - up) + src[j:j + w] * up            # and back into the untouched take
    return x.astype("f4")


def echo(x, much=.2, bpm=150, steps=3, times=4):
    """Quiet repeats, side to side, each darker. Put it on after the glitch."""
    L = round(steps * 60 / bpm / 4 * S); y = np.zeros((len(x) + times * L, 2), "f4"); y[:len(x)] = x; z = x.mean(1)
    for k in range(1, times + 1): z = lp(hp(z, 250, 1), 3800, 1); y[k * L:k * L + len(z)] += (z * much * .6 ** (k - 1))[:, None] * ((1.2, .35) if k % 2 else (.35, 1.2))
    return y
