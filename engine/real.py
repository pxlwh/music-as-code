"""Plucked and struck instruments rebuilt from measurements of real ones (measured.json, made by measure.py).

Every partial is a sine with the fades the real one had, and the knock is noise with the real knock's shape. A note between
two measured ones is a blend of both. Nothing is sampled. name(midi, seconds, vel, var, R) -> stereo.
"""
import json
from functools import lru_cache
from pathlib import Path
import numpy as np
from voices import S, HOP, bp, ease, hp, hz, sin, tm, up, wander

DATA = json.loads((Path(__file__).resolve().parent / "measured.json").read_text())


@lru_cache(None)
def _near(kind, m, skip=None):
    """The measured notes either side of m, with their shares."""
    D = {}
    for r in DATA[kind]:
        if r["midi"] != skip and (r["midi"] not in D or r["left"] < D[r["midi"]]["left"]): D[r["midi"]] = r
    k = sorted(D); lo = max([q for q in k if q <= m], default=k[0]); hi = min([q for q in k if q >= m], default=k[-1])
    return [(1., D[lo])] if lo == hi else [((hi - m) / (hi - lo), D[lo]), ((m - lo) / (hi - lo), D[hi])]


def _band(w, lo, hi, n): z = bp(w, lo, hi, 2); return z / (z.std() + 1e-9)


def build(kind, m, d, v, R, tone=0., knock=1., tail=.5, rel=.1, string=True, wide=.35, skip=None):
    """tone: dB per octave of tilt on top of what velocity does."""
    f0 = float(hz(m)); t = tm(d + tail); n = len(t); tb = np.arange(n // HOP + 2) * HOP / S; out = np.zeros((n, 2)); near = _near(kind, round(m), skip); P = {}
    for w, r in near:
        k = 2 ** ((r["midi"] - m) / 24)                               # between measured notes, higher ones die a little sooner
        for ratio, fades, i in r["parts"]:
            key = i if string else 0 if ratio == 1 else (r["midi"], i); q = P.setdefault(key, [0., 0., 0.]); e = sum(a * np.exp(-tb / (T * k)) for a, T in fades)
            q[0] += w * ratio; q[1] += w; q[2] = q[2] + w * e
    slope = tone - 5.5 * (1 - v)
    for i, (ratio, w, e) in enumerate(P.values()):
        f = f0 * ratio / w
        if f > 17000: continue
        g = 10 ** (slope * max(0., np.log2(f / max(f0, 250.))) / 20) * R.uniform(.9, 1.1); s = wide * np.sin(2.4 * i + 1) * (i > 0)
        x = sin(f * t + R.uniform(0, .02)) * up(e, n) * g; out[:, 0] += x * np.sqrt(1 - s); out[:, 1] += x * np.sqrt(1 + s)
    k = min(n, int(.5 * S)); from_ = np.geomspace(90, 16000, 9); w_ = R.standard_normal((k, 2)) * .5 + R.standard_normal(k)[:, None] * .85
    for b, (lo, hi) in enumerate(zip(from_, from_[1:])):
        e = sum(w * sum(a * np.exp(-t[:k] / T) for a, T in r["knock"][b]) for w, r in near)
        if np.ndim(e): out[:k] += _band(w_, lo, hi, k) * (e * knock * (.35 + .65 * v) * 10 ** (slope * max(0., b - 2) / 40) * ease((k / S - t[:k]) / .05))[:, None]
    return hp(out, max(25, .5 * f0)) * (ease(t / .0008) * np.exp(-np.maximum(t - d, 0) / rel) * ease((t[-1] - t) / .06))[:, None]


# var 0 plain, 1 softer and rounder, 2 harder and brighter
def nylon(m, d, v, var, R): return build("guitar", m, d, v, R, [0, -3., 2.][var], [1, .6, 1.5][var], .5, .08)
def harp(m, d, v, var, R): return build("harp", m, max(d, .5), v, R, [0, -3., 2.][var], [1, .6, 1.3][var], 1.6, .5)
def piano(m, d, v, var, R): return build("upright", m, d, v, R, [0, -4., 1.5][var], [1, .7, 1.2][var], .5, .09)
def upright_bass(m, d, v, var, R): return build("bass", m, d, v, R, [0, -3., 2.5][var], [1, .5, 1.8][var], .35, .06, wide=0)
def marimba(m, d, v, var, R): return build("marimba", m, max(d, .3) + .3, v, R, [0, -3., 2.5][var], [1, .5, 1.6][var], .7, .3, False, .2)
def vibes(m, d, v, var, R):
    x = build("vibes", m, d, v, R, [-1., -4., 1.][var], [.7, .3, 1.][var], .8, .2, False, .2); t = np.arange(len(x)) / S; fan = .5 + .5 * sin(5.2 * t + R.random())
    return x * np.stack([1 - .32 * fan, 1 - .32 * (1 - .8 * fan)], 1)
