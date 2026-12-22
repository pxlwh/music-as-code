"""Pitched instruments. note(voice, midi, seconds, vel, var) -> float32 stereo at 48 kHz."""
import ctypes as ct
import os
import subprocess as sp
import zlib
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import signal as ss

S, HOP = 48000, 64
HERE = Path(__file__).resolve().parent


def _load():
    src, lib = HERE / "strings.cpp", HERE / "build/strings.so"
    if not lib.exists() or lib.stat().st_mtime < src.stat().st_mtime:
        lib.parent.mkdir(exist_ok=True)
        tmp = lib.with_suffix(f".{os.getpid()}")
        sp.check_call(["g++", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", str(src), "-o", str(tmp)])
        os.replace(tmp, lib)
    c = ct.CDLL(str(lib))
    F, D, I = (np.ctypeslib.ndpointer(t, flags="C") for t in ("f4", "f8", "i4"))
    n, r = ct.c_int, ct.c_float
    c.synth.argtypes = [F, n, n, D, F, F, F, F, I, F, F, F, F]
    c.harm.argtypes = [F, n, n, D, F, F, r, r]
    c.bank.argtypes = [F, F, n, n, D, D, D, D]
    c.svf.argtypes = [F, n, n, F, r, n]
    c.diffuse.argtypes = [F, n, n, n, r]
    for k in (c.synth, c.harm, c.bank, c.svf, c.diffuse):
        k.restype = None
    return c


C = _load()
hz = lambda m: 440 * 2 ** ((np.asarray(m, float) - 69) / 12)
tm = lambda d: np.arange(round(d * S)) / S
sin = lambda p: np.sin(2 * np.pi * p)
clip = lambda x: np.clip(x, 0, 1)
ease = lambda x: clip(x) ** 2 * (3 - 2 * clip(x))
phase = lambda f: np.cumsum(f) / S


@lru_cache(None)
def _sos(f, kind, n):
    return ss.butter(n, f, kind, fs=S, output="sos")


def lp(x, f, n=2): return ss.sosfilt(_sos(f, "lowpass", n), x, axis=0)
def hp(x, f, n=2): return ss.sosfilt(_sos(f, "highpass", n), x, axis=0)
def bp(x, l, h, n=1): return ss.sosfilt(_sos((l, h), "bandpass", n), x, axis=0)


def peq(x, f, q, db):
    """Peaking equaliser."""
    a, w = 10 ** (db / 40), 2 * np.pi * f / S
    al = np.sin(w) / 2 / q
    return ss.lfilter([1 + al * a, -2 * np.cos(w), 1 - al * a], [1 + al / a, -2 * np.cos(w), 1 - al / a], x, axis=0)


def move(x, fc, q=.7, mode=0):
    """Filter with a moving cutoff. mode 0 low, 1 band, 2 high."""
    y = np.array(x, "f4", order="C")
    C.svf(y, len(y), 1 if y.ndim == 1 else 2, np.broadcast_to(np.asarray(fc, "f4"), len(y)).copy(), 1 / q, mode)
    return y


def pan(x, p): return x[:, None] * np.sqrt(np.array([1 - p, 1 + p]))


def width(x, s, cut=0):
    """Scale the side signal, and remove it below cut."""
    m, d = x.mean(1), (x[:, 0] - x[:, 1]) / 2
    if cut:
        d = hp(d, cut, 4)
    return np.stack([m + s * d, m - s * d], 1)


def wander(R, n, rate, k=1):
    """k smooth random curves, about -1..1, changing `rate` times a second, one value per block."""
    m = n // HOP + 2
    x = np.arange(m) * HOP / S * rate
    pts = R.uniform(-1, 1, (k, int(x[-1]) + 3))
    i, w = x.astype(int), ease(x % 1)
    return pts[:, i] * (1 - w) + pts[:, i + 1] * w


def up(c, n):
    """Block-rate curve to sample rate."""
    return np.interp(np.arange(n) / HOP, np.arange(len(c)), c)


def env(t, d, atk, rel, dec=1., sus=1.):
    """Smooth attack, decay toward sus, release from wherever it was at d."""
    h = np.minimum(t, d)
    a = ease(h / atk) * (sus + (1 - sus) * np.exp(-np.maximum(h - atk, 0) / dec))
    r = np.maximum(t - d, 0)
    return a * np.exp(-r / rel * 4.6) * clip((t[-1] - t) / (rel * .3)) ** 2


def synth(f, cents, pans, level, R, fc, q=.7, drive=.5, kind=None, w=.5):
    n, k = len(f), len(cents)
    b = lambda v: np.broadcast_to(np.asarray(v, "f4"), n).copy()
    out = np.zeros((n, 2), "f4")
    g = np.sqrt(np.stack([1 - np.asarray(pans, float), 1 + np.asarray(pans, float)])) * np.asarray(level, float)
    ph = R.random(k) if hasattr(R, "random") else np.asarray(R, float)
    C.synth(out, n, k, np.asarray(f, "f8").copy(), (2 ** (np.asarray(cents) / 1200)).astype("f4").copy(order="C"),
            g[0].astype("f4"), g[1].astype("f4"), ph.astype("f4"),
            np.asarray(kind if kind is not None else [0] * k, "i4"), b(w), b(fc), b(1 / np.asarray(q)), b(drive))
    return out


def harm(out, p, amp, offset, side=0.):
    C.harm(out, len(p), len(amp), np.asarray(p, "f8").copy(), amp.astype("f4").copy(order="C"),
           np.asarray(offset, "f4").copy(), np.sqrt(1 - side), np.sqrt(1 + side))


def bank(x, f, rt, gl, gr):
    k = np.asarray(f) < 19000
    out = np.zeros((len(x), 2), "f4")
    a = [np.asarray(v, "f8")[k].copy() for v in (f, rt, gl, gr)]
    C.bank(np.asarray(x, "f4").copy(), out, len(x), len(a[0]), *a)
    return out


def noise(R, n, ch=0): return R.standard_normal((n, ch) if ch else n).astype("f4")


def pitch(t, m, var, R, slide=(-.3, -2., 1.7), glide=(.018, .055, .04), depth=.2, rate=5.4, late=.16, rise=.35):
    """Gliding frequency with a little human drift, and the late vibrato on its own (-1..1)."""
    n = len(t)
    vib = ease((t - late) / rise) * (1 + .25 * up(wander(R, n, 1.3)[0], n))
    vib = vib * sin(phase(rate + .5 * ease((t - late) / 1.5) + .3 * up(wander(R, n, 1.1)[0], n)))
    return hz(m + slide[var] * np.exp(-(t / glide[var]) ** 1.4) + .035 * up(wander(R, n, 2.2)[0], n) + depth * vib), vib


# leads

def lead_sun(m, d, v, var, R):
    t = tm(d + .2); n = len(t)
    f, vib = pitch(t, m, var, R, depth=.23, late=.14, rise=.4)
    spread = np.array([0, 0, -7, 8, -14, 13, -20, 22, 1204, 1195])
    c = spread[:, None] + 3.2 * wander(R, n, 1.6, 10); c[:2] = 0
    lv = np.array([.62, .5, .36, .36, .3, .3, .22, .22, .10 + .1 * v, .10 + .1 * v])
    mouth = up(wander(R, n, 1.7)[0], n)
    hold = ease((t - .1) / .7)                       # long notes open up
    key = (hz(m) / 554) ** .45
    fc = key * (900 + 3300 * v ** 1.2 * (.66 + .34 * hold) + 420 * mouth) * (1 + .13 * vib) + 3600 * v ** 1.5 * np.exp(-t / .055) * key
    if var == 1: fc *= .45 + .55 * ease(t / .16)
    q, drv = .95, .5 + .45 * v
    x = synth(f, c[:2], [0, 0], lv[:2], (.5, .28), fc, q, drv, [0, 1], .44 + .15 * sin(.37 * t + .2 * R.random()))
    # the detuned layers leave the fundamental to the centre, so the body never beats away
    w = synth(f, c[2:], [-.45, .45, .7, -.7, -.95, .95, .6, -.6], lv[2:], R, fc * 1.15, q, drv)
    x = x + 1.15 * hp(w, round(1.7 * float(hz(m))))
    p = phase(f)
    x += pan(.16 * sin(p) + .1 * sin(2 * p + .1), 0)
    # a throat that moves from "oh" to "ah" as the note goes on
    o = move(x, 620 + 420 * hold + 130 * mouth, 2.4, 1) * .35 + move(x, 2500 + 350 * hold - 200 * mouth, 3, 1) * (.38 + .38 * v)
    x = width(peq(x * .72 + o, float(hz(m)), 1.2, -2.5), 1.45, 260)      # sing on the overtones, not the pitch
    air = bp(noise(R, n, 2), 2800, 8200) * (.010 + .055 * np.exp(-t / .03) * (.4 + v))[:, None]
    e = env(t, d, [.007, .03, .004][var], .17, .16, .8) * (1 + .14 * hold)
    return peq(hp(x + air, 130), 4600, .9, -2) * e[:, None]


def lead_far(m, d, v, var, R):
    t = tm(d + .34); n = len(t); nb = n // HOP + 2; tb = np.arange(nb) * HOP / S
    f, vib = pitch(t, m, var, R, (-.16, -2.2, 1.2), (.05, .1, .07), .15, 4.5, .32, .8)
    f0 = float(hz(m)); H = max(3, min(26, int(9500 / f0)))
    h = np.arange(1, H + 1)[:, None]
    # pressure sets how many partials speak: soft is nearly a sine, hard is reedy
    atk = [.055, .13, .024][var]
    blow = ease(tb / (atk * 1.7)) * (.8 + .2 * ease((tb - .2) / .9) + .15 * wander(R, n, 2.6)[0] + .05 * wander(R, n, 9)[0] + .07 * vib[::HOP][np.minimum(np.arange(nb), (n - 1) // HOP)])
    blow *= np.where(tb > d, np.exp(-(tb - d) / .16), 1) * (.5 + .55 * v)
    slope = 2.75 - 1.75 * clip(blow)
    odd = np.where(h % 2 == 1, 1., np.minimum(.07 + .055 * h, .75))
    fh = h * f0
    body = 1 + 1.5 * np.exp(-((np.log2(fh / 1250)) / .42) ** 2) + .9 * np.exp(-((np.log2(fh / 2900)) / .3) ** 2)
    flick = 1 + .24 * wander(R, n, 3.1, H) * (1 - 1 / h)
    amp = odd * h ** -slope * body * flick * (fh < 9500) / (1 + (fh / 3600) ** 3) * (.7 + .3 * blow)
    out = np.zeros((n, 2), "f4"); p = phase(f)
    off = R.uniform(-.06, .06, H)
    harm(out, p, amp, off)
    # a second, bowed layer wanders around the first without ever cancelling it
    for side, c in ((-.8, 1.1), (.8, 1.4)):
        q = p + .16 * up(wander(R, n, c)[0], n) + side * .05
        harm(out, q, .36 * amp ** .88 * (h < 14) * (.75 + .25 * wander(R, n, 1.4)), R.uniform(-.1, .1, H), side)
    # breath: pushed through the tube once per reed cycle, louder as the note begins and ends
    b = up(blow, n); reed = .45 + .55 * clip(.5 + .8 * sin(p + .2)) ** 2
    puff = 1 + 2.2 * np.exp(-t / .05) + .9 * np.exp(-((t - d - .05) / .06) ** 2)
    raw = noise(R, n, 2) * .75 + noise(R, n)[:, None] * .65
    breath = move(raw, np.minimum(f * 3, 2600), 1.6, 1) * .8 + bp(raw, 1500, 5200) * .42 + move(raw, f, 5, 1) * .35
    e = env(t, d, atk, .3, 1.2, .92)
    out = out * e[:, None] + breath * (reed * puff * (.028 + .035 * b) * env(t, d, atk * .5, .32))[:, None]
    return width(hp(out, 90), 1.35, 200)


# struck things

def tine(m, d, v, var, R):
    f = float(hz(m)); ring = np.clip(2.6 * (262 / f) ** .5, .7, 3.4)
    rel = .22; t = np.arange(round((d + rel) * 2 * S)) / S / 2
    hit = clip(v * [1, .72, 1.25][var]) if var != 2 else min(1.15, v * 1.2)
    p = f * t + .012 * np.exp(-t / .02)
    s = sin(p) * (.72 * np.exp(-t / ring) + .28 * np.exp(-t / .12)) + .13 * sin(2.003 * p) * np.exp(-t / ring * 2)
    s += hit ** 1.6 * (.28 * sin(6.27 * p + .1) * np.exp(-t / .11) + .08 * sin(11.4 * p) * np.exp(-t / .035)) * (f * 11.4 < 17000)
    # the tine swings past a pickup set slightly off centre: that asymmetry is the bark
    k = .7 + 3.2 * hit ** 1.5
    y = np.tanh(k * (s + .32)) - np.tanh(k * .32)
    y = ss.resample_poly(y / np.tanh(k), 1, 2)
    t = tm(d + rel)[:len(y)]; y = y[:len(t)]; n = len(t)
    y = y * .8 + .3 * ss.resample_poly(s, 1, 2)[:n]
    y = move(y, 1500 + 5200 * hit + 1500 * np.exp(-t / .1), .7)
    y = peq(peq(hp(y, 55), 1900, .8, 3 * hit), 330, .8, -2)
    y += lp(noise(R, n), 1500) * .22 * np.exp(-t / .007) * (.4 + hit)
    # stereo: slow opposite tremolo, plus a short chorus
    i = np.arange(n); wob = lambda a: np.interp(i - S * (.009 + .0022 * sin(.7 * t + a)), i, y, left=0)
    x = np.stack([y + .38 * wob(0), y + .38 * wob(.5)], 1) + pan(wob(.25) * .25, 0)
    trem = .17 * sin(4.1 * t + R.random()) * ease(t / .3)
    x *= np.stack([1 + trem, 1 - trem], 1)
    return x * (ease(t / .0012) * env(t, d, .0001, rel))[:, None]


def dulcimer(m, d, v, var, R):
    f = float(hz(m)); t = tm(max(d, .25) + 1.5); n = len(t)
    hit = [1, .6, 1.3][var] * (.35 + .65 * v)
    B = 1.6e-4 * (f / 262) ** 1.2
    fr, rt, gl, gr = [], [], [], []
    for cents, side, g in ((-6.5, -.62, 1), (4.5, .55, .93), (.6, -.1, .8), (10.5, .8, .42)):
        h = np.arange(1, 1 + min(34, int(15500 / f)))
        c = cents + R.uniform(-1.2, 1.2)
        fr.append(f * 2 ** (c / 1200) * h * np.sqrt(1 + B * h * h))
        rt.append(np.clip(3.3 * (262 / f) ** .55, .9, 4.2) / (1 + .11 * h ** 1.15) * R.uniform(.85, 1.15, len(h)))
        a = g * abs(np.sin(np.pi * h * .137)) / h ** .62 / (1 + (fr[-1] / (1500 + 6300 * hit ** 1.3)) ** 2) * R.uniform(.75, 1.2, len(h))
        gl.append(a * np.sqrt(1 - side)); gr.append(a * np.sqrt(1 + side))
    # small wooden hammer: a short push, then it bounces
    x = np.zeros(n, "f4")
    gap = [.052, .068, .036][var] * R.uniform(.92, 1.08)
    for at, g in ((0, 1.), (gap, [.4, .22, .72][var]), (gap * 1.75, [.13, 0, .34][var])):
        w = int(S * (.00075 - .0003 * min(hit, 1.2))); i = round(at * S)
        x[i:i + w] += g * np.hanning(w) / w * 12
        z = np.exp(-np.arange(2400) / S / .0035)
        x[i:i + 2400] += g * (.05 + .06 * hit) * (R.standard_normal(2400) * z)[:n - i]
    y = bank(x, *(np.concatenate(q) for q in (fr, rt, gl, gr)))
    s = np.array([176, 243, 338, 512, 790, 1180.]) * R.uniform(.98, 1.02, 6)
    y += bank(x, s, [.16, .14, .12, .1, .07, .05], [.4, .5, .5, .4, .3, .2], [.5, .35, .5, .5, .25, .25]) * .55
    y += bp(x, 1800, 7000)[:, None] * [.5, .42]
    y *= ease(t / .0005)[:, None]
    y = peq(hp(y, 110), 2700, .8, 1.5)
    r = np.maximum(t - d, 0)
    return y * (np.exp(-r / .42) * clip((t[-1] - t) / .25) ** 2)[:, None]


def bell(m, d, v, var, R):
    f = float(hz(m)); t = tm(max(d, .4) + 3.2); n = len(t)
    hit = [1, .55, 1.35][var] * (.35 + .65 * v)
    # hum, prime, quint, nominal, tenth and upwards; the minor tierce is kept faint so it suits major chords
    r = np.array([.501, 1, 1.189, 1.503, 2, 2.514, 2.667, 3.011, 4.09, 5.36, 6.71, 8.12, 9.6])
    a = np.array([.22, 1, .09, .2, .8, .3, .16, .32, .3, .2, .14, .09, .06])
    a = a / (1 + (r * f / (1500 + 4300 * hit)) ** 2)
    T = np.clip(7.5 * (330 / f) ** .4, 3, 10) / (.55 + .5 * r) * R.uniform(.9, 1.1, len(r))
    split = 1 + R.uniform(.0004, .0011, len(r))      # cast bronze is never round: every partial beats
    side = R.uniform(-.45, .45, len(r))
    x = np.zeros(n, "f4"); w = int(S * (.0022 - .0009 * min(hit, 1.3)))
    x[:w] = np.hanning(w) / w * 12
    x[:4800] += .05 * hit * R.standard_normal(4800) * np.exp(-np.arange(4800) / S / .008)
    y = bank(x, np.r_[r * f, r * f * split], np.r_[T, T * .9],
             np.r_[a * np.sqrt(1 - side), .7 * a * np.sqrt(1 + side)], np.r_[a * np.sqrt(1 + side), .7 * a * np.sqrt(1 - side)])
    # distance: the strike arrives smeared by the air between
    far = lp(y, 5200).astype("f4", order="C")
    for a_, b_ in ((331, 331), (757, 757), (1327, 1327), (2111, 2111), (47, 61)):
        C.diffuse(far, n, a_, b_, .62)
    y = .3 * y + .8 * far
    y = lp(hp(y, max(150, .6 * f)), 8000, 1) * ease(t / .0008)[:, None]
    return y * (np.exp(-np.maximum(t - d, 0) / 1.1) * clip((t[-1] - t) / .7) ** 2)[:, None]


def carrier(m, d, v, var, R):
    d = min(d, .5); rel = .2; t = tm(d + rel); n = len(t); tb = np.arange(n // HOP + 2) * HOP / S
    f = float(hz(m)); H = max(3, min(12, int(9000 / f))); h = np.arange(1, H + 1)[:, None]
    lift = [1, .7, 1.35][var] * (.45 + .55 * v)
    # round body, with a nasal third harmonic that speaks first and folds away
    a = np.array([1, .36, .52, .11, .2, .05, .07, .03, .03, .02, .015, .01])[:H, None]
    amp = a * np.where(h > 1, lift * np.exp(-tb * (2.5 + 2.4 * h)), 1) * np.exp(-tb / .3) / (1 + (h * f / 4200) ** 2)
    bend = -.10 * np.exp(-t / .012) + .02 * sin(.9 * t + R.random())
    p = phase(f * 2 ** (bend / 12)); out = np.zeros((n, 2), "f4")
    for side, c, g in ((0, 0, .8), (-.85, -4.5, .42), (.85, 4.5, .42)):
        harm(out, p * 2 ** (c / 1200) + side * .04, g * amp, R.uniform(-.02, .02, H), side)
    out += move(noise(R, n, 2), min(3 * f, 5000), 2, 1) * (.07 * lift * env(t, .02, .004, .06))[:, None]
    return hp(out, 120) * env(t, d, [.007, .014, .004][var], rel)[:, None]


# pads

VOWEL = {"a": (740, 1130, 2500, 3400, 4600), "o": (460, 850, 2480, 3300, 4500), "u": (340, 760, 2350, 3200, 4400),
         "e": (520, 1780, 2520, 3500, 4700)}


def _pad(d, atk, var):
    return min([atk, atk * 1.7, atk * .4][var], max(.03, .6 * d))


def choir(m, d, v, var, R):
    rel = .8; t = tm(d + rel); n = len(t); nb = n // HOP + 2; tb = np.arange(nb) * HOP / S
    f0 = float(hz(m)); H = max(4, min(64, int(12500 / f0))); h = np.arange(1, H + 1)[:, None]
    e = env(t, d, _pad(d, .42, var), rel)
    big = 1 + .16 * clip((m - 58) / 14)              # smaller throats higher up
    path = [("u", "a", "o"), ("u", "o", "u"), ("a", "e", "a")][var]
    x = ease(tb / 1.3) + .5 - .5 * np.cos(2 * np.pi * np.maximum(tb - 1.8, 0) / R.uniform(5, 6.5))
    F = np.array([np.interp(x, [0, 1, 2], [VOWEL[q][i] for q in path]) for i in range(5)]) * big
    out = np.zeros((n, 2), "f4"); K = 7
    for k in range(K):
        s = R.uniform(.955, 1.045)
        cents = 9 * R.uniform(-1, 1) + 9 * wander(R, n, 2.4)[0] + 3 * wander(R, n, 11)[0] - 60 * np.exp(-tb / .07) * R.uniform(.2, 1)
        cents = cents + (9 + 13 * R.random()) * ease((tb - .3) / .8) * sin(phase(np.full(nb, R.uniform(4.6, 5.9) * HOP)) + R.random())
        f = f0 * 2 ** (cents / 1200); g = 0
        w = s * F * (1 + .03 * wander(R, n, 1.1, 5)); w[0] = np.maximum(w[0], 1.03 * f)   # singers open up to stay on the note
        for i, (lv, bw) in enumerate(((1, 95), (.62, 125), (.3, 190), (.2, 260), (.1, 330))):
            g = g + lv * (.6 + .5 * v if i else 1) / (1 + ((h * f - w[i]) / bw) ** 2) ** .75
        amp = (g + .03) * h ** -(1.15 - .35 * v) * (1 + (h * f / 5600) ** 4) ** -1 * (h * f < 14000) * (1 + .18 * wander(R, n, 1.5)[0])
        lag = clip((tb - .05 * R.random() * k / 3) / .12)
        harm(out, phase(up(f, n)), amp * lag * (2.4 if k == 3 else .75), R.random(H), np.linspace(-.95, .95, K)[k])
    z = noise(R, n, 2); br = sum(move(z, up(F[i], n), 5, 1) * g for i, g in ((0, .5), (1, .7), (2, .8), (3, .6)))
    out = out + br * .16 * (1 + .5 * np.exp(-t / .2))[:, None]
    return width(peq(hp(out, 110), 420, .7, -2), 1.35, 200) * e[:, None]


def strings(m, d, v, var, R):
    rel = .5; t = tm(d + rel); n = len(t); nb = n // HOP + 2; tb = np.arange(nb) * HOP / S; K = 9
    f0 = float(hz(m))
    vib = np.stack([sin(phase(np.full(nb, r * HOP)) + q) for r, q in zip(R.uniform(4.9, 6.3, K), R.random(K))])
    c = (np.r_[0, R.permutation(np.linspace(-12, 12, K - 1))][:, None] + 5 * wander(R, n, 1.9, K)
         + 2.2 * wander(R, n, 25, K) + vib * R.uniform(7, 15, K)[:, None] * ease((tb - .25) / .6) - 25 * np.exp(-tb / .05) * R.random((K, 1)))
    # bows turn every couple of seconds: a dip, some scrape, a new push
    turn = np.zeros(nb)
    for q in np.arange(R.uniform(1.5, 1.9), d - .4, 1.75):
        turn += np.exp(-((tb - q - R.uniform(-.1, .1)) / .06) ** 2)
    press = .85 + .15 * wander(R, n, 2.1)[0] - .3 * turn
    pu = up(press, n)
    A = _pad(d, .22, var); swell = ease(t / (A * 2.2 + .25))
    fc = (1300 + 4200 * v + f0 * 1.5) * pu ** 1.5 * (.4 + .6 * swell) * np.exp(-np.maximum(t - d, 0) / .5)
    x = synth(np.full(n, f0), c, np.r_[0, R.permutation(np.linspace(-.95, .95, K - 1))], np.r_[.85, np.full(K - 1, .36)], R, fc, .6, .3)
    b = x * .55
    for f, q, g in ((285, 3, .5), (470, 4, .4), (760, 4, .3), (1220, 3, .45), (2700, 1.6, .5)):
        b += move(x, np.full(n, f), q, 1) * g
    # rosin: noise let through while the string slips
    p = phase(np.full(n, f0) * (1 + .002 * pu)); slip = .35 + .65 * clip(1 - 2.2 * (p % 1)) ** .5
    z = lp(bp(noise(R, n, 2), 1500, 4200), 6500) * .5 + bp(noise(R, n, 2), 700, 1800) * .4
    scr = slip * (.022 + .022 * v) * (1 + 1.6 * up(turn, n) + 1.5 * np.exp(-t / .12)) * (.7 + .3 * up(wander(R, n, 14)[0], n))
    return width(hp(b + z * scr[:, None], 120), 1.45, 200) * (env(t, d, A, rel) * pu)[:, None]


def brass(m, d, v, var, R):
    rel = .35; t = tm(d + rel); n = len(t); f0 = float(hz(m)); K = 7
    A = _pad(d, .5, var); tb = np.arange(n // HOP + 2) * HOP / S
    c = (np.array([0, -6, 7, -12, 13, 1, -1])[:, None] + 4 * wander(R, n, 2.2, K) + 3 * wander(R, n, 30, K) * np.exp(-tb / .3)
         - np.array([20, 45, 30, 60, 25, 40, 35])[:, None] * np.exp(-tb / (.05 + .1 * A)))
    c[5] += 1200; c[6] = c[0]
    swell = ease(t / max(.12, min(1.8 * A + .25, d))) * (.86 + .14 * up(wander(R, n, 1.6)[0], n))
    fc = f0 * 1.2 + (450 + (1500 + 2300 * v) * v ** .4 * swell ** 1.6) * (f0 / 277) ** .3
    fc = fc * np.exp(-np.maximum(t - d, 0) / .14)
    ph = R.random(K); ph[[0, 6]] = .5, .34
    x = synth(np.full(n, f0), c, [0, -.55, .55, .9, -.9, .4, -.4], [.75, .38, .38, .3, .3, .13, .42], ph, fc, .9, .35 + .7 * v * swell,
              [0, 0, 0, 0, 0, 0, 1], .32)
    # bell of the horn, and lips that rattle as it opens
    buzz = 1 + .10 * v * swell * up(wander(R, n, 45)[0], n)
    x = x * .8 + move(x, 560 + 700 * swell, 1.6, 1) * .7 + move(x, np.full(n, 1900), 2, 1) * .35
    x += bp(noise(R, n, 2), 900, 4200) * (.03 * swell * v + .05 * np.exp(-t / .06))[:, None]
    return width(peq(hp(x, 100), 330, .8, -2), 1.3, 200) * (env(t, d, A, rel) * (.55 + .45 * swell) * buzz)[:, None]


def bow(m, d, v, var, R):
    rel = 1.3; t = tm(d + rel); n = len(t); f0 = float(hz(m)); nb = n // HOP + 2
    r = np.array([1, 1.007, 2.0, 2.76, 3.39, 4.18, 5.40, 6.73, 8.93, 11.1])
    a = np.array([1, .6, .34, .42, .2, .22, .2, .13, .10, .07]) / (1 + (r * f0 / (2600 + 3800 * v)) ** 2)
    out = np.zeros((n, 2), "f4"); A = _pad(d, .7, var); tb = np.arange(nb) * HOP / S
    for i, (q, g) in enumerate(zip(r, a)):
        if q * f0 > 12000: break
        # each mode catches and lets go of the bow in its own time
        w = wander(R, n, 1.1 + .25 * i, 2); jit = wander(R, n, 16)[0]
        catch = ease((tb - .16 * i * R.random()) / (A + .1 * i))
        for side, z, det in ((-.75, w[0], -1), (.75, w[1], 1)):
            p = phase(q * f0 * up(1 + det * .0011 + .0012 * w[0] + .0004 * jit + .012 * np.exp(-tb / .12), n))
            level = clip(.62 + .38 * z * min(1, .5 + .2 * i) + .08 * jit)
            harm(out, p, (level * catch * g)[None], [R.random()], side)
    # the scrape itself rings the plate
    grip = clip(.6 + .4 * up(wander(R, n, 7)[0], n)) * (.5 + .5 * clip(2 * ((phase(np.full(n, f0 / 4 if f0 > 300 else f0 / 2)) % 1)) - .6))
    x = bp(noise(R, n), 300, 7000) * grip * env(t, d, A * .5, rel * .5)
    rt = 1.4 / (.6 + .4 * r); side = R.uniform(-.8, .8, len(r))
    out += bank(x, r * f0 * R.uniform(.997, 1.003, len(r)), rt, .012 * a ** .6 * np.sqrt(1 - side), .012 * a ** .6 * np.sqrt(1 + side))
    out += bp(x, 2200, 7500)[:, None] * [.05, .042]
    return hp(out, max(110, .7 * f0), 3) * env(t, d, A, rel)[:, None]


def stab(m, d, v, var, R):
    d = min(d, .3); rel = .16; t = tm(d + rel); n = len(t); f0 = float(hz(m))
    f = f0 * 2 ** ([0, -.8, .5][var] * np.exp(-t / .025) / 12) * np.ones(n)
    hit = [1, .7, 1.3][var] * (.4 + .6 * v)
    fc = 300 * (f0 / 277) ** .5 + 210 + 2100 * hit * np.exp(-t / .055) + 420 * hit * np.exp(-t / .2)
    x = synth(f, np.array([0, -8, 9, -1200])[:, None] + 2 * wander(R, n, 2, 4), [0, -.85, .85, 0], [.5, .5, .5, .14],
              R, fc, 1.5, .9, [1, 0, 0, 0], .36 + .1 * sin(.6 * t + R.random()))
    x = x + .4 * np.tanh(2.2 * bp(x, 500, 1500))
    x += bp(noise(R, n, 2), 900, 4000) * (.10 * hit * np.exp(-t / .012))[:, None]
    return hp(x, 170, 3) * (env(t, d, .0035, rel) * (.25 + .75 * np.exp(-t / .13)))[:, None]


# basses: everything under 110 Hz is one mono sine, so the level never beats

def _under(f, t, warmth):
    p = phase(f); f0 = f[-1]
    low = clip((44 - f0) / 18)                       # lift the octave when the fundamental is nearly infrasonic
    s = sin(p) + warmth * (.10 + .3 * low) * sin(2 * p + .02) + warmth * .05 * sin(3 * p)
    return p, s


def _glide(m, t, var, by=(0, -5, 5), dt=.05):
    return hz(m + by[var] * np.exp(-(t / dt) ** 1.3)) * np.ones(len(t))


def sub(m, d, v, var, R):
    t = tm(d + .07); f = _glide(m, t, var); p, s = _under(f, t, 1.)
    s += .35 * sin(2 * p) * np.exp(-t / .03) + .18 * sin(3 * p) * np.exp(-t / .02)
    k = .9 + 1.2 * v
    y = (np.tanh(k * s + .3) - np.tanh(.3)) / np.tanh(k)
    return pan(.84 * hp(lp(y, 1100), 18, 1) * env(t, d, .006, .065, .3, .9), 0)


def reese(m, d, v, var, R, at=0.):
    """at is where the note falls in a four-bar sweep, 0..1, so the churn runs on from note to note."""
    t = tm(d + .09); n = len(t); f = _glide(m, t, var % 3); turn = 2 * np.pi * (at + .17 * t); f0 = float(hz(m)); p, s = _under(f, t, .5)
    # detuning fixed in Hz keeps the churn at one speed on every note
    det = np.array([-.55, .62, -1.35, 1.2, -.3, .33]) / f0 * 1731
    c = np.repeat(det[:, None], n // HOP + 2, 1) + 1.5 * wander(R, n, 1.2, 6); c[4:] += 1200
    lfo = .5 - .5 * np.cos(2 * turn + .5); open_ = [1, .8, 1.5, 1.4][var] * (.35 + .65 * v)
    fc = 260 + open_ * (560 + 1500 * lfo ** 1.5 + 900 * np.exp(-t / .06))
    x = synth(f, c, [-.7, .7, .8, -.8, .5, -.5], [.55, .55, .45, .45, .3, .3], np.array([.1, .35, .6, .85, .2, .7]), fc, 1.3, 1.1)
    # two notches sweeping against each other
    for a, b, g in ((420, 900, 1), (1500, 1300, -1)):
        x = x - .85 * move(x, a + b * (.5 + .5 * sin(g * turn + .2)), 1.4, 1)
    x = np.tanh(1.7 * hp(x, 115, 3)); x = .75 * x + .5 * bp(np.tanh(2.5 * x), 500, 2400)
    x = lp(width(hp(x, 120, 4), 1.15, 170), 5200)
    e = env(t, d, .006, .085)
    return (pan(.56 * np.tanh(1.15 * s) / np.tanh(1.15), 0) + [1.7, 1.7, 1.7, 2.5][var] * (.24 + .19 * v) * x) * e[:, None]


def organ(m, d, v, var, R):
    t = tm(d + .06); n = len(t); f0 = float(hz(m)); nb = n // HOP + 2; tb = np.arange(nb) * HOP / S
    f = _glide(m, t, var, (0, -3, 7), .022); p, s = _under(f, t, .6)
    h = np.arange(1, 17)[:, None]; hit = [1, .75, 1.3][var] * (.4 + .6 * v)
    a = np.zeros((16, 1)); a[[1, 2, 3, 5, 7, 9, 11, 15], 0] = [.62, .5, .34, .24, .15, .08, .06, .04]
    amp = a * (.42 + .58 * np.exp(-tb / .09)) * np.exp(-tb * h * .3) / (1 + (h * f0 / (500 + 1700 * hit)) ** 2)
    x = np.zeros((n, 2), "f4")
    for side, c, q in ((-.75, -5, 0), (.75, 5, .13)):
        harm(x, p * 2 ** (c / 1200) + .02 * sin(1.1 * t + q), amp, np.zeros(16), side)
    x = width(hp(np.tanh(1.5 * x), 100, 3), 1.3, 170)
    click = bp(noise(R, n), 900, 4200) * np.exp(-t / .0035) * .5 + sin(phase(np.full(n, 1150.))) * np.exp(-t / .004) * .3
    e = env(t, d, .003, .055, .22, .78)
    return pan(.56 * np.tanh(1.2 * s) / np.tanh(1.2) * e, 0) + (.3 + .25 * v) * x * e[:, None] + pan(click * hit * .32 * ease(t / .0006), 0)


VOICES = ("lead_sun", "lead_far", "tine", "dulcimer", "carrier", "choir", "strings", "brass", "stab", "bow", "bell",
          "reese", "sub", "organ")
GRID = np.arange(36, 101, 2)
# dB, one value per GRID note, that brings each voice to the same K-weighted loudness (python voices.py gains VOICE)
GAIN = {
    "lead_sun": [1.2, 1.1, 0.2, -0.3, -0.3, -1.4, -1.8, -2.6, -2.8, -3.2, -3.4, -3.5, -4.0, -3.9, -4.2, -4.1, -4.7,
        -4.9, -5.3, -5.8, -6.1, -6.0, -5.8, -6.0, -5.8, -5.5, -6.1, -5.6, -5.3, -5.5, -6.7, -7.9, -8.7],
    "lead_far": [-5.7, -6.3, -7.2, -8.2, -9.5, -9.8, -10.6, -10.9, -11.5, -11.8, -11.3, -12.0, -12.1, -11.9, -11.4,
        -12.0, -13.3, -13.4, -12.8, -12.6, -11.9, -12.4, -13.2, -15.6, -17.6, -19.5, -19.6, -18.1, -16.7, -14.8,
        -14.0, -14.9, -16.3],
    "tine": [-4.6, -6.9, -9.1, -10.6, -11.0, -10.4, -10.2, -9.4, -8.9, -10.3, -9.3, -7.8, -9.7, -10.0, -8.6, -10.3,
        -9.6, -10.5, -10.0, -10.4, -10.8, -11.7, -11.8, -11.8, -12.4, -14.1, -13.8, -14.2, -14.4, -15.4, -15.4, -15.9,
        -15.2],
    "dulcimer": [-30.1, -30.7, -30.5, -30.1, -30.7, -30.7, -29.4, -29.7, -29.7, -30.6, -29.1, -29.4, -28.6, -28.0,
        -28.7, -28.2, -27.5, -27.0, -26.6, -25.8, -25.1, -24.6, -23.9, -23.0, -23.4, -21.5, -20.7, -20.1, -19.1,
        -18.5, -17.1, -15.8, -15.7],
    "carrier": [1.5, 0.2, -1.1, -2.4, -3.6, -4.7, -5.6, -6.3, -6.7, -7.1, -7.3, -7.2, -7.3, -7.3, -6.9, -6.9, -6.6,
        -6.4, -6.2, -5.8, -5.6, -5.4, -5.3, -5.5, -5.4, -5.5, -5.5, -5.5, -5.7, -5.8, -5.8, -5.5, -5.1],
    "choir": [-10.5, -12.0, -11.7, -12.1, -12.4, -12.6, -13.2, -13.2, -14.0, -13.7, -14.9, -15.2, -15.0, -14.0, -13.8,
        -15.4, -16.8, -16.5, -17.4, -17.7, -18.2, -19.6, -20.3, -21.0, -22.7, -23.5, -24.3, -22.9, -21.7, -21.4,
        -21.6, -20.7, -21.3],
    "strings": [7.8, 7.7, 6.9, 5.9, 6.3, 5.5, 4.2, 3.9, 4.6, 4.9, 3.3, 1.7, 1.2, 1.0, 1.9, 1.9, 1.5, 1.5, 2.2, 2.6,
        1.1, 1.5, 1.7, 2.2, 1.7, 0.0, 0.3, 0.5, 1.5, 1.6, 0.6, -0.4, -0.4],
    "brass": [0.1, -0.6, -0.6, -1.5, -2.2, -2.7, -2.9, -3.5, -3.9, -4.2, -4.3, -4.4, -5.1, -5.1, -5.6, -5.4, -5.7,
        -6.1, -6.5, -7.0, -7.7, -7.2, -8.3, -8.8, -9.6, -9.6, -9.7, -10.3, -10.3, -10.6, -10.1, -9.8, -9.1],
    "stab": [3.5, 2.4, 2.1, 1.9, 1.3, 0.4, 0.2, -0.4, -0.5, -1.7, -2.2, -2.4, -3.5, -3.8, -3.8, -3.8, -4.3, -5.1,
        -4.7, -5.0, -5.9, -6.1, -6.0, -6.5, -6.3, -5.8, -5.9, -6.2, -6.1, -5.1, -4.7, -4.6, -4.0],
    "bow": [-5.1, -5.4, -6.5, -7.5, -8.5, -10.2, -10.4, -11.7, -12.3, -11.3, -12.0, -11.5, -12.1, -12.4, -12.6, -12.5,
        -12.7, -11.9, -12.2, -12.2, -11.8, -12.3, -12.2, -12.5, -12.3, -12.7, -12.5, -13.1, -13.0, -13.2, -13.2,
        -13.7, -13.3],
    "bell": [-20.5, -21.3, -24.7, -24.3, -25.0, -23.1, -24.7, -25.6, -28.1, -25.3, -25.7, -24.2, -25.8, -27.3, -27.3,
        -22.0, -23.0, -21.4, -23.6, -22.0, -21.6, -17.8, -17.6, -14.5, -13.4, -7.8, -9.3, -7.0, -5.5, -4.1, -6.0,
        -1.7, -4.7],
}


@lru_cache(32)
def _raw(voice, midi, ms5, v20, var, *at):
    R = np.random.default_rng(zlib.crc32(f"{voice} {midi} {ms5} {v20} {var}".encode()))
    return globals()[voice](midi, ms5 / 200, v20 / 20, var, R, *at).astype("f4")


def _knee(x):
    """Straight up to .7, then bends so it never passes 1."""
    a = abs(x)
    return np.where(a > .7, np.sign(x) * (.7 + .3 * np.tanh((a - .7) / .3)), x)


def note(voice, midi, seconds, vel=1.0, var=0, *at):
    x = _raw(voice, float(midi), max(2, round(seconds * 200)), max(1, round(min(vel, 1.2) * 20)), int(var), *at)
    g = 10 ** (np.interp(midi, GRID, GAIN[voice]) / 20) if voice in GAIN else 1
    return (_knee(x * g) * vel).astype("f4")


def loud(x, win=.4):
    """Loudest K-weighted stretch of `win` seconds, in LUFS."""
    y = ss.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0)
    y = ss.lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)
    c = np.r_[0, np.cumsum((y ** 2).sum(1))]; w = min(len(y), int(win * S))
    return -.691 + 10 * np.log10((c[w:] - c[:-w]).max() / w + 1e-12)


# phrase to test each voice with: (start, midi, seconds, vel, var)
TUNE = ((0, 65, .5, .8, 0), (.5, 68, .22, .7, 0), (.72, 72, .16, .8, 0), (.88, 75, .12, .95, 2), (1., 77, .75, 1, 1),
        (1.8, 72, .12, .5, 0), (1.95, 68, .8, .6, 1))
LINE = ((0, 37, .4, 1, 0), (.45, 37, .1, .8, 0), (.6, 32, .3, 1, 0), (.95, 29, .5, 1, 1), (1.5, 34, .2, .9, 2), (1.75, 41, .6, 1, 0))
LOW = ("reese", "sub", "organ")
# loudness each voice is brought to at vel 1
AIM = dict(lead_sun=-9, lead_far=-9, tine=-9.5, dulcimer=-12, carrier=-10, choir=-9, strings=-9.5, brass=-9, stab=-11.5,
           bow=-9, bell=-10)


def demo(v):
    line = LINE if v in LOW else TUNE
    parts = [(s, m - 12 * (v in ("lead_far", "strings", "choir", "brass", "stab")), d, a, k) for s, m, d, a, k in line]
    hold = (29,) if v in LOW else (53, 60, 65, 68)
    parts += [(3.4, m, 3.2, .8 if v not in LOW else 1, 0) for m in hold]
    y = np.zeros((12 * S, 2), "f4")
    for s, m, d, a, k in parts:
        x = note(v, m, d, a, k); i = int(s * S); y[i:i + len(x)] += x
    return y


def gains(v):
    out = []
    for m in GRID:
        ms5 = 500 if v in ("choir", "strings", "brass", "bow") else 160
        out.append(round(float(AIM[v] - np.mean([loud(_raw(v, float(m), ms5 + k, 20, 0)) for k in range(4)])), 1))
    return out


def check(v):
    import time
    bad = []
    for m in (28, 33, 41) if v in LOW else (46, 53, 65, 77, 89):
        for d in (.06, .3, 2.5):
            for k in (0, 1, 2):
                for a in (.3, 1):
                    x = note(v, m, d, a, k); pk = abs(x).max()
                    if not np.isfinite(x).all(): bad.append(("nan", m, d, k))
                    if max(abs(x[0]).max(), abs(x[-1]).max()) > 1e-3: bad.append(("edge", m, d, k))
                    if pk > a * 1.03 or (a == 1 and d > .2 and pk < .25): bad.append(("peak", m, d, k, a, round(float(pk), 2)))
                    if x.dtype != np.float32 or x.ndim != 2 or len(x) < d * S and v not in ("stab", "carrier"): bad.append(("shape", m, d))
    _raw.cache_clear(); t = time.time(); y = demo(v); t = time.time() - t
    np.save(HERE / f"build/voice_{v}.npy", y)
    held = [note(v, m, 1, 1) for m in ((28, 31, 34, 37) if v in LOW else (53, 58, 63, 68, 73, 77))]
    ld = [loud(x) for x in held]; pk = [float(abs(x).max()) for x in held]
    sd = 10 * np.log10(((y[:, 0] - y[:, 1]) ** 2).sum() / ((y[:, 0] + y[:, 1]) ** 2).sum() + 1e-9)
    print(f"{v:9} loud {np.mean(ld):6.1f} +-{np.ptp(ld) / 2:.1f}  peak {min(pk):.2f}-{max(pk):.2f}  side/mid {sd:5.1f}"
          f"  render {t * 1e3:4.0f} ms  {'ok' if not bad else bad[:6]}")


if __name__ == "__main__":
    import sys
    if sys.argv[1:2] == ["gains"]:
        for v in sys.argv[2:]:
            print(f'    "{v}": {gains(v)},')
    else:
        for v in sys.argv[1:] or VOICES:
            check(v)
