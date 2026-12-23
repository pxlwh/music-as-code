"""Clean, moving versions of the sounds in classic.py, behind the same functions.

Saws are band limited and run through a 4x oversampled filter (kernels.cpp). A repeated note takes the
next of three takes, so nothing is ever the same sample twice in a row. LEVEL holds each sound at the
loudness of the one it replaces; `python levels.py` measures it.
"""
from collections import Counter
from functools import lru_cache as cache
import numpy as np
import kit as drums
from classic import room
from voices import S, HOP, hz, tm, sin, ease, phase, pan, wander, up, synth, harm, noise, move, hp, bp, lp, width, peq, tine

LEVEL = {}
try:
    from bright_levels import LEVEL
except ImportError:
    pass
GRID = np.arange(24, 109, 6)
_turn = Counter()


def rn(*k): return np.random.default_rng([ord(c) for c in repr(k)])
def fresh(): _turn.clear()
def _take(*k): _turn[k] += 1; return _turn[k] % 3
def _fit(x, name, n): return (x * 10 ** (np.interp(n, GRID, LEVEL.get(name, np.zeros(len(GRID)))) / 20)).astype("f")


def _cents(c, n, R, drift): return np.asarray(c, float)[:, None] + drift * wander(R, n, 1.5, len(c))


@cache(None)
def _light(n, mode, touch, take, sec):
    R = rn("light", n, mode, touch, take); f0 = float(hz(n))
    t = tm(sec or {"p": 1.6, "s": .72, "l": 1.52, "v": 1.56, "w": 2.33, "u": 1.62, "h": 2.2}[mode]); N = len(t); key = (f0 / 523) ** .4
    if mode in "lv":                                                      # the voice that carries the tunes
        soft = mode == "v"
        vib = ease((t - .13) / .3) * sin(phase(5.5 + .4 * up(wander(R, N, 1.2)[0], N)))
        f = f0 * 2 ** (([-.18, -2, 1.14][touch] * np.exp(-(t / .03) ** 1.2) + (.12 if soft else .16) * vib) / 12)
        hold = ease((t - .08) / .6); fc = key * ((1250 + 700 * hold) if soft else (2500 + 1900 * hold)) * (1 + .1 * vib) + (900 if soft else 3400) * np.exp(-t / .06)
        core = synth(f, _cents([0, 0, 0], N, R, 0), [0, 0, 0], [.55, .42, .42], np.array([.5, .1, 0]), fc, 1., .7, [0, 1, 2], .42 + .1 * sin(.6 * t + R.random()))
        c = [-9, 10, -17, 19, 1206, 1193]
        side = synth(f, _cents(c, N, R, 3.5), [-.5, .5, .9, -.9, .7, -.7], [.36, .36, .28, .28, .11, .11], R, fc * 1.2, .9, .7)
        x = core + 1.1 * hp(side, max(150, 1.4 * f0))
        x += (.25 if soft else .45) * move(x, 900 + 700 * hold + 250 * vib, 2.2, 1)       # opens like a mouth
        x += bp(noise(R, N, 2), 3000, 9000) * (.05 * np.exp(-t / .03) + .008)[:, None]
        x = width(x, 1.25, 220) * (ease(t / .009) * (.8 + .2 * np.exp(-t / .13)))[:, None]
    elif mode == "u":                                                     # chords: a short breath in the filter on every hit
        fc = key * (900 + 2600 * np.exp(-t / .16) + 1100 * ease(t / 1.1))
        x = synth(np.full(N, f0), _cents([-12, 11, -4, 5, -19, 18, 1203], N, R, 4), [-.9, .9, .4, -.4, .7, -.7, 0], [.4, .4, .42, .42, .28, .28, .12], R, fc, 1.05, .8)
        x = width(x, 1.2, 200) * ease(t / .006)[:, None]
    elif mode == "w":                                                     # wide pad: slow, breathing, never closed
        fc = key * (1000 + 700 * up(wander(R, N, .8)[0], N) + 900 * ease(t / 1.4))
        x = synth(np.full(N, f0), _cents([-14, 13, -6, 7, 0, 1200], N, R, 6), [-.95, .95, .55, -.55, 0, 0], [.36, .36, .36, .36, .3, .12], R, fc, .7, .4)
        p = phase(np.full(N, f0)); x += pan(.35 * sin(p) + .12 * sin(2 * p), 0)
        x += bp(noise(R, N, 2), 2 * f0, min(9 * f0, 9000)) * .03
        x = width(x, 1.4, 220) * ease(t / .2)[:, None]
    elif mode == "h":                                                     # high halo
        x = np.zeros((N, 2), "f4"); H = max(2, min(8, int(9000 / f0))); h = np.arange(1, H + 1)[:, None]
        for side, c in ((-.85, -5), (.85, 5), (0, 0)):
            amp = np.array([1, .3, .16, .1, .05, .04, .02, .02])[:H, None] * (.7 + .3 * wander(R, N, 1.7, H))
            harm(x, phase(f0 * 2 ** ((c + 3 * up(wander(R, N, 1.1)[0], N)) / 1200)) + side * .07, .5 * amp, R.random(H), side)
        x *= (ease(t / .4) * np.exp(-t / 1.7))[:, None]
    elif mode == "p":                                                     # glass
        H = max(3, min(12, int(12000 / f0))); h = np.arange(1, H + 1)[:, None]; tb = np.arange(N // HOP + 2) * HOP / S
        a = np.array([1, .30, .26, .07, .15, .04, .07, .02, .03, .02, .01, .01])[:H, None]
        x = np.zeros((N, 2), "f4")
        for side, c in ((-.6, -3), (.6, 3.5)):
            harm(x, phase(np.full(N, f0 * 2 ** (c / 1200))), .6 * a * np.exp(-tb * (1.7 + 1.5 * h)) * (1 + .1 * wander(R, N, 3, H)), R.uniform(-.05, .05, H), side)
        x += bp(noise(R, N, 2), 3500, 11000) * (.09 * np.exp(-t / .006))[:, None]; x *= ease(t / .0025)[:, None]
    else:                                                                 # "s": sixteenth-note pluck, each one opened a little differently
        o = [1, .72, 1.35][take]; fc = key * (520 + 5200 * o * np.exp(-t / .045) + 700 * np.exp(-t / .2))
        x = synth(np.full(N, f0), _cents([-6, 7, 0], N, R, 2), [-.7, .7, 0], [.5, .5, .5], np.array([.1, .55, .3]), fc, 1.8, .9, [0, 0, 1], .33)
        x *= (ease(t / .002) * np.exp(-t / .13))[:, None]
    return x.astype("f4")


def light(n, mode, touch=0, sec=None): return _fit(_light(n, mode, touch, _take(n, mode), sec), mode, n)


@cache(None)
def _key(n, kind, take):
    R = rn("key", n, kind, take); hit = [.72, .62, .82][take]
    if kind: return tine(n, 3.6, hit, 0, R).astype("f4")
    # felt piano: stiff strings, three to a note, the two outer ones slowly beating
    f0 = float(hz(n)); t = tm(5.5); N = len(t); H = max(4, min(22, int(8500 / f0))); h = np.arange(1, H + 1); tb = np.arange(N // HOP + 2) * HOP / S
    B = 7e-5 * (f0 / 262) ** 1.1; strike = abs(np.sin(np.pi * h * .121)) / h ** 1.15 / (1 + (h * f0 / (900 + 1700 * hit)) ** 2)
    x = np.zeros((N, 2), "f4")
    for side, c, g in ((-.35, -1.1, .8), (.1, 0, 1), (.45, 1.3, .75)):
        for i, a in zip(h, strike):
            d = (.55 + f0 / 900) * i ** .55; e = g * a * (.55 * np.exp(-tb * d * 2.4) + .45 * np.exp(-tb * d * .55))
            harm(x, phase(np.full(N, i * f0 * np.sqrt(1 + B * i * i) * 2 ** (c / 1200))), e[None], [R.uniform(-.03, .03)], side)
    thud = lp(noise(R, N), 700) * np.exp(-t / .018) * .5 + bp(noise(R, N), 900, 3600) * np.exp(-t / .008) * .16
    return ((x / strike.sum() + pan(thud * .3, -.1)) * (ease(t / .004) * np.minimum(1, (t[-1] - t) / .3))[:, None]).astype("f4")


def key(n, kind=0): return _fit(_key(n, kind, _take(n, "key", kind)), "me"[kind], n)


@cache(None)
def _ping(n, take):
    R = rn("ping", n, take); t = tm(.45); p = phase(hz(n) * 2 ** (.5 * np.exp(-t / .008) / 12))
    x = pan(sin(p) + .15 * sin(3 * p) * np.exp(-t / .03), 0) * (ease(t / .002) * np.exp(-t / .08))[:, None]
    return (x + bp(noise(R, len(t), 2), 4000, 10000) * (.05 * np.exp(-t / .004))[:, None]).astype("f4")


def ping(n): return _fit(_ping(n, _take(n, "ping")), "ping", n)


@cache(None)
def _low(n, style, take):
    """One mono sine at the bottom. The middle is detuned in Hz, so it churns at one speed on every note."""
    R = rn("low", n, style); t = tm(3.3); N = len(t); f0 = float(hz(n)); f = f0 * 2 ** (-.4 * np.exp(-t / .02) / 12); p = phase(f)
    deep = np.tanh(1.3 * (sin(p) + (.10 + .12 * (n < 30)) * sin(2 * p) + (.09 if not style else .03) * sin(3 * p)))
    x = pan(deep, 0)
    if style:
        det = np.array([-.5, .57, -1.25, 1.1, -.28, .3]) / f0 * 1731; c = np.repeat(det[:, None], N // HOP + 2, 1) + 1.5 * wander(R, N, 1.2, 6); c[4:] += 1200
        turn = take / 3 + (.19, .31, .47)[style - 1] * t; lfo = .5 - .5 * sin(turn + .25)
        fc = (380, 700, 950)[style - 1] + (500, 1500, 2300)[style - 1] * lfo ** 1.4 + 900 * np.exp(-t / .05)
        m = synth(f, c, [-.7, .7, .8, -.8, .5, -.5], [.55, .55, .45, .45, .3, .3], np.array([.1, .35, .6, .85, .2, .7]), fc, (1., 1.2, 1.6)[style - 1], 1.1)
        m = m - .7 * move(m, 420 + 900 * (.5 + .5 * sin(turn * 1.5)), 1.4, 1)
        x = x + (.42, .6, .66)[style - 1] * width(hp(np.tanh(1.6 * m), 118, 4), 1.2, 170)
    return (x * ease(t / .005)[:, None]).astype("f4")


def low(n, style): return _fit(_low(n, style, _take("low")), f"low{style}", n)


@cache(None)
def _pulse(n, ms):
    t = tm(ms / 1000); f0 = float(hz(n)); N = len(t); p = phase(f0 * 2 ** (-.7 * np.exp(-t / .012) / 12) * np.ones(N))
    m = synth(np.full(N, 2 * f0), np.repeat([[-5.], [6.]], N // HOP + 2, 1), [-.5, .5], [.5, .5], np.array([.2, .45]), 420 + 1500 * np.exp(-t / .05), 1.1, .9)
    x = pan(np.tanh(1.3 * (sin(p) + .14 * sin(2 * p))), 0) + .35 * hp(m, 118, 3)
    return (x * (ease(t / .008) * ease((t[-1] - t) / .025))[:, None]).astype("f4")


def pulse(n, sec): return _fit(_pulse(n, round(sec * 1000)), "pulse", n)


# drums: the modelled kit, tuned a little up for this record's lighter, quicker feel
HITS = {"k": ("kick", 0), "s": ("snare", 1), "r": ("snare2", -1), "l": ("clap", 1), "h": ("hat", 0), "o": ("open", 0), "w": ("ride", 0), "c": ("crash", 0)}


@cache(None)
def _drum(k, v):
    name, tune = HITS[k]; x = drums.hit(name, v)
    if tune:
        q = np.arange(0, len(x) - 1, 2 ** (tune / 12)); i = q.astype(int); x = x[i] * (1 - (q - i))[:, None] + x[i + 1] * (q - i)[:, None]
    return x.astype("f4")


def drum(k, v=0): return _fit(_drum(k, _take("drum", k) if k in "how" else v), "drum_" + k, 60)
def crash(): return _fit(_drum("c", 0), "drum_c", 60)


# breaks: the player asks for slices of the old take by number; give it the same stroke from the new one
OLD = "BhhgRhhgghBhRhhgBhhBRhghhhBgRhghBhBgRhgghhBhRBhhBhhgRhhBghBgrhRg"
KIND = {"K": "B", "k": "B", "S": "R", "R": "R", "f": "R", "s": "r", "g": "g", "d": "g", ".": "h"}


@cache(None)
def _stroke(take, index, old):
    new = [KIND.get(c, "h") for c in drums.PERF[take]["play"]]; want = old[index]
    same = [i for i, c in enumerate(new) if c == want] or [i for i, c in enumerate(new) if c in "Rr"]
    return same[old[:index].count(want) % len(same)]


def piece(take, index, pitch, back=False, old=OLD):
    return _fit(drums.chop(take, _stroke(take, index, old), 4500 / S, pitch, bool(back)), f"take{take}", 60)
