"""no_carrier on the shared engine. Score, arrangement and edits come from ../Source, which runs at 44.1 kHz."""
import subprocess as sp
from pathlib import Path
import numpy as np
from port import *
from voices import tm, sin, ease, phase, up, wander, synth, hp, bp, lp, move, width, clip

SRC = Path(__file__).resolve().parent.parent / "Source"
ALBUM = "no_carrier"
TITLES = ("no_carrier",)
MASTER = {"lufs": (-10.3, -10.3), "levelling": (.28, .28), "width": 1.05, "floor": -8, "tone": []}
NAMES = ("score", "strings", "pressure", "breaks")
PARTS = [NAMES, ("space",)]
R = np.random.default_rng(180)


def setup():
    if not Path("synth.so").exists():
        sp.check_call(["g++", "-std=c++17", "-fPIC", "-shared", "-O3", "-ffast-math", str(SRC / "synth.cpp"), "-o", "synth.so"])


def like(new, old, win=.08):
    """A new drum at the loudness of the one it replaces. Every hit is struck afresh."""
    def f(*a):
        x = rate(new(*a), 44100); return x * 10 ** ((loud(two(old(*a)), win) - loud(x, win)) / 20)
    return f


def drums(m):
    def shell(layer, hard): return kit.snare_hit(R, vel=max(.12, hard) ** .6, **kit.PERF[layer]["snare"])
    def metal(layer, accent):
        if accent == 2: return kit.crash_hit(R, 1.85)
        if accent == 1: return kit.hat_hit(R, .9, R.uniform(.4, .8))
        return kit.hat_hit(R, .85, R.uniform(0, .05)) if layer else kit.ride_hit(R, .8, 0, .9)
    m.jacket = like(lambda layer, hard: kit.kick_hit(R, (61, 66)[layer] * R.uniform(.99, 1.01), .8, .06, .03, 1.1, 1.3, .3), m.jacket)
    m.shell = like(shell, m.shell); m.metal = like(metal, m.metal)
    m.tom = like(lambda n: kit.hit("tom", {51: 3, 47: 2, 43: 1, 40: 0}[n]), m.tom)
    ring = m.ring; m.ring = like(lambda: kit.hit("snare2", 0), lambda: ring)()
    m.ride = like(lambda: kit.ride_hit(R, .85, 0, 1.16), m.ride)


def reese(m):
    def f(at, d, n, v, detune, intensity):
        t = tm(d * m.U + .25); N = len(t); h = voices.hz(n) * 2 ** ((detune * np.exp(-t / .091) + .08 * sin(1.1 * t)) / 12)
        g = np.random.default_rng(int(at * 100)); f0 = float(voices.hz(n)); fl = .5 + .5 * sin(.76 * t + .09 * at)
        det = np.array([-.55, .62, -1.35, 1.2, -.3, .33]) / f0 * 1731                    # hertz, so it churns alike on every note
        c = np.repeat(det[:, None], N // voices.HOP + 2, 1) + 1.5 * wander(g, N, 1.2, 6); c[:4] += 1200; c[4:] += 1902
        fc = 278 + intensity * (970 + 985 * fl + 1730 * np.exp(-t / .09)) + 290 * fl
        x = synth(h, c, [-.7, .7, .85, -.85, .5, -.5], [.55, .55, .45, .45, .3, .3], g, fc, 1.2, 1.2)
        x = x - .8 * move(x, 420 + 900 * (.5 + .5 * sin(.21 * t + .05 * at)), 1.4, 1)
        x = np.tanh(1.8 * hp(x, 97, 3)); x = lp(.8 * x + .45 * bp(np.tanh(2.5 * x), 500, 2400), 5500)
        hold = d * m.U
        return x * (ease(t / .018) * np.exp(-np.maximum(t - hold, 0) / .043) * clip((t[-1] - t) / .01))[:, None]
    stand_in(m, "reese", "reese", f)


def choir(m):
    def f(at, d, n, v): return voices.note("choir", n, d * m.U + 1.2, .85, int(at // 16) % 2)
    stand_in(m, "choir", "choir", f, .8)


def part(name):
    setup(); (m,), every = source(SRC, name)
    swap(every, sat=drive)
    if name == "score": choir(m); m.seed(1); m.atmosphere(); m.melody()
    if name == "strings": m.play()
    if name == "pressure": reese(m); m.compose()
    if name == "breaks": drums(m); m.play()
    if name == "space": m.fx(); m.returns()


def finish():
    (m,), every = source(SRC, "mixdown"); swap(every, sat=drive)
    x = rate(m.premix(), S, 44100)[:176 * S]
    return x, [0, len(x)]
