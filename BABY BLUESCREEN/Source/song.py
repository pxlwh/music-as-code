"""BABY BLUESCREEN. 170 BPM. A robot girl sings one hook while the song keeps crashing into another genre under her."""
import os, sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[2] / "engine"), str(Path(__file__).resolve().parent)]; sys.dont_write_bytecode = True
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
from scipy import signal as ss
import kit
from bank import note
from instruments import over
from mix import Track, mix
from pattern import breaks, rng
from play import Part, bend, clashes
from voices import S, bp, ease, hp, hz, lp, move, noise, peq, phase, sin, tm
from words import CHORD, HOOK, RISE, VERSE
if os.environ.get("SINGER"): sys.path.insert(0, os.environ["SINGER"]); from singer import sing       # the released version has a private singer
else: from voice import sing
BPM, BARS = 170, 62; T = 60 / BPM; U = T / 4; OUT = Path(__file__).resolve().parent / "build"
FORM = [("boot", 0, 4), ("sugar", 4, 12), ("cache", 12, 20), ("restart", 20, 22), ("overload", 22, 30), ("meltdown", 30, 38), ("frozen", 38, 40), ("sorry", 40, 44), ("reboot", 44, 60), ("bye", 60, 62)]
LOW = -5                                                                     # her comfortable key
KEY = lambda b: LOW + (2 if b >= 44 else 0)
def prog(b):
    """The chord under a bar."""
    if b < 12: return "FGea"[max(0, b - 4) // 2] if b >= 4 else "Fa"[b // 2]
    if b < 20: return "FEaC"[(b - 12) // 2]
    if b < 22: return "E"
    if b < 30: return "FEaC"[(b - 22) // 2]
    if b < 38: return "FGea"[(b - 30) // 2]
    if b < 44: return "aaaC"[(b - 38) // 2] if b < 42 else "C"
    return ("FGeaFEaC"[(b - 44) // 2] if b < 60 else "F")
def root(b): r = CHORD[prog(b)][0] + KEY(b); return r if r >= 26 else r + 12
def tones(b): return sorted((m + LOW if m + LOW >= 55 else m + LOW + 12) + KEY(b) - LOW for m in CHORD[prog(b)][1])
P = lambda name, **k: Part(BPM, BARS * 4 + 4, name, **{**dict(loose=0.), **k})
sec = lambda bar, step=0.: (bar * 16 + step) * U


# ---- the girl
import json; PICKS = json.loads((Path(__file__).resolve().parent / "takes.json").read_text())      # which of many takes the private singer uses for each line
@lru_cache(None)
def line(text, notes, up=0, **k):
    k = {**dict(sung=True), **PICKS.get(f"{text}|{up}", {}), **dict(crisp=.6, clear=.6), **k}
    k.setdefault("bright", 1.5); return sing(text, [(a * U + 1., m + up, d * U * .97) for a, m, d in notes], **k)
key = lambda l: (l[0], tuple(l[1]))
def third(b, m):
    """The nearest chord note at least three half steps under."""
    c = [t + o for t in tones(b) for o in (-12, 0, 12) if 3 <= m - t - o <= 9]; return max(c)


def crush(x, rate, bits):
    """An old sound card."""
    k = int(S / rate); return np.round(np.repeat(x[::k], k, 0)[:len(x)] * 2 ** bits) / 2 ** bits


def girl():
    p = P("girl")
    def say(b, l, g=1., wide=0., high=0., under=0., **k):
        t, x = line(*key(l), KEY(b), **k); at = sec(b) - 1 + t; p.put(at, x, g)
        for a, m, d in l[1]: p.log.append((b * 4 + a / 4, m + KEY(b), d / 4 * .95, "girl"))
        if wide:
            for s, c in ((-1, -13), (1, 12)): t, y = line(*key(l), KEY(b), cents=c, seed=5 + s, breath=1.1, vib=.12, **{"head": 1. + .03 * s, **k}); p.put(sec(b) - 1 + t + .009 + .006 * s, y, g * wide * .6, .85 * s)
        if high: t, y = line(*key(l), KEY(b), octave=1, head=1.1, breath=1.4, seed=9); p.put(sec(b) - 1 + t, y, g * high, .3)
        if under:
            low = (l[0], tuple((a, third(b, m + KEY(b)) - KEY(b), d) for a, m, d in l[1]))
            for s in (-1, 1): t, y = line(*low, KEY(b), cents=7 * s, seed=20 + s, breath=.8, head=.96); p.put(sec(b) - 1 + t + .006 * (s + 1), y, g * under, .6 * s)
    for i in range(4): say(4 + 2 * i, HOOK[i], 1.45, .3)
    for i in range(4): say(12 + 2 * i, VERSE[i], 1.3, .22, under=.3 if i % 2 else 0)
    say(20, RISE, .62, .4, rasp=.35)
    for i in range(4): say(22 + 2 * i, HOOK[4 + i], 1., .42, .2, rasp=.25)
    say(40, HOOK[6], .8, breath=1.5); say(42, HOOK[7], .8, breath=1.5)
    for i in range(8): say(44 + 2 * i, HOOK[i], 1.15, .42, .16 if i > 3 else 0, .42 if i > 1 else 0, rasp=.15)
    return p


def echo():
    """Pieces of her, thrown around: answers in the gaps, then a sampler having a breakdown."""
    p = P("echo"); R = rng("echo", 4)
    M = 1.35                                                               # louder while she is falling apart
    def bit(l, k, up=0, long=2., shift=0):                                  # syllable k of a line, cut on the grid, pitched like a tape
        t, x = line(*key(l), up + LOW); a = l[1][k][0]; i = int((1 + a * U - t) * S) - 500; y = x[max(0, i):i + int(long * U * S * 2 ** (shift / 12))]
        if shift: q = np.arange(0, len(y) - 1, 2 ** (shift / 12)); y = np.interp(q, np.arange(len(y)), y)
        n = min(len(y) // 4, 400); y = y.copy(); y[:100] *= np.linspace(0, 1, 100); y[-n:] *= np.linspace(1, 0, n); return y
    hi, me = ("hello", ((0, 64, 2), (3, 69, 7))), ("i love you", ((0, 72, 2), (3, 71, 3), (6, 67, 9)))
    for b, l in ((1, hi), (2, me)): t, x = line(*l, LOW, head=1.05, vib=0., glide=.02); p.put(sec(b, 4) - 1 + t, crush(x, 9000, 6), .9)
    for i in range(4):                                                      # last word bounces across
        n = len(HOOK[i][1]) - 1
        for j, a in enumerate((22, 25, 28)): p.put(sec(4 + 2 * i, a), hp(bit(HOOK[i], n, 0, 2.6), 500), .34 * .72 ** j, (-.8, .8, -.5)[j])
        for j, a in enumerate((30, 30.67, 31.33)):
            if i % 2: p.put(sec(4 + 2 * i, a), bit(HOOK[i], 0, 0, .64, 12), .3, .5)
    for i in range(4):
        for a in ((24, 26, 27, 28, 30) if i % 2 == 0 else (24, 25, 26, 28, 29, 30, 31)): p.put(sec(22 + 2 * i, a), bit(HOOK[4 + i], 2, 0, .9, (0, 12)[a % 3 == 0]), .55, (-.6, .6)[a % 2])
    for b in range(30, 38):
        l = HOOK[(b - 30) // 2]; n = len(l[1]); a = 0.
        while a < 16:
            d = float(R.choice([1, 1.5, 2, 3, 4], p=[.3, .15, .3, .15, .1])); d = min(d, 16 - a); k = int(R.integers(n)); how = R.random(); s = int(R.choice([0, 0, 0, 12, -12]))
            if how < .24:
                m = int(R.choice([3, 4, 6]))
                for j in range(m): p.put(sec(b, a + d * j / m), bit(l, k, 0, d / m, s), M * (.6 + .3 * j / m), .7 * np.sin(2.4 * j))
            elif how < .82: x = bit(l, k, 0, d, s); p.put(sec(b, a), x[::-1].copy() if how < .36 else x, M * .8, R.uniform(-.5, .5))
            a += d
    for i in range(8):
        n = len(HOOK[i][1]) - 1
        for j, a in enumerate((24, 26, 27, 29, 30)): p.put(sec(44 + 2 * i, a), bit(HOOK[i], (n, 0, 0, 1, n)[j], 2, 1.2, (0, 12, 12, 0, 12)[j]), .42, (-.7, .7)[j % 2])
    t, x = line("okay bye", ((0, 72, 2), (2, 69, 2), (5, 65, 8)), LOW + 2, head=1.05, vib=0., glide=.02); p.put(sec(60, 8) - 1 + t, crush(x, 9000, 6), .9)
    return p


# ---- low end
@lru_cache(None)
def gabber(m, d, dirt=1.):
    t = tm(d + .01); f = float(hz(m)); p = phase(f + 230 * np.exp(-t / .016) + 1400 * np.exp(-t / .0016)); s = sin(p)
    def tear(x):
        for lo, mid, k in ((70, 420, 26), (120, 760, 12)): x = np.tanh(k * dirt * x + .2) - np.tanh(.2); x = peq(x - .8 * lp(x, lo / 4, 1), mid / 4, .8, 7); x = x / (abs(x).max() + 1e-9)
        return np.tanh(2.2 * x)
    b = lp(hp(over(s * (1 + .5 * np.exp(-t / .03)), tear), 120, 3), 8500); low = lp(np.tanh(1.8 * s), 125, 3); b *= .95 * low.std() / b.std()
    return np.tanh(1.1 * (b * (.45 + .55 * np.exp(-t / .13)) + .9 * low * (.5 + .5 * np.exp(-t / .16)))) * ease(t / .0006) * ease((t[-1] - t) / .02)


HITS = []
def kicks():
    p = P("kicks")
    def hit(b, a, x, g=1.): p.put(sec(b, a), x, g); HITS.append((sec(b, a), min(1., g)))
    for b in range(4, 20):
        for a in ((0, 6, 10) if b % 2 == 0 else (0, 3, 10)): hit(b, a, kit.hit("kick2", a % 4), .72 if a else .85)
    for a in (0, 8, 12, 14): hit(20, a, kit.hit("kick", 0), .8)
    for b in range(22, 30):
        for a in (0, 4, 8, 12): hit(b, a, gabber(root(b), 2.6 * U, .5), .95)
        if b % 4 == 1: hit(b, 14, gabber(root(b), 1.6 * U, .5), .8)
    for b in range(30, 38):
        for a in ((0, 10) if b % 2 == 0 else (0, 3, 10)): hit(b, a, gabber(root(b), 1.9 * U, .8), 1.)
    for b in range(44, 60):
        r = root(b)
        if b in (51,): st = [(0, 3), (4, 3), (8, 1.8), (10, 1.8), (12, .95), (13, .95), (14, .95), (15, .95)]
        elif b == 58: st = [(a, 1.8) for a in range(0, 16, 2)]
        elif b == 59: st = [(a, .95) for a in range(8)] + [(8 + a / 2, .47) for a in range(12)]
        else: st = [(a, 2.9) for a in (0, 4, 8, 12)]
        for a, d in st: hit(b, a, gabber(r, round(d * U, 5), 1.), 1. if d > 1 else .85)
    hit(60, 0, gabber(root(60), 1.5, .8), 1.); return p


def bass():
    p = P("bass")
    def low(b, a, m, d, inst="long_808", v=.95, dive=0, g=1., ms=90):
        x = note(inst, m, round(d * U, 5), v, 0, int(a) % 5); x = bend(x, dive, ms) if dive else x; p.put(sec(b, a), x, g); p.log.append((b * 4 + a / 4, m, d / 4, inst))
    for b in range(4, 20, 2):                                                 # a sliding 808
        r = root(b); up = r + 12 if r + 12 <= 48 else r
        for a, m, d, v in ((0, r, 5.6, 0), (6, r, 3.6, 0), (10, r, 5.4, 0), (16, r, 2.8, 0), (19, up, 3, -12), (24, r, 1.8, 0), (26, r, 5.2, 12 if b % 4 == 2 else 7)): low(b, a, m, d, dive=v)
    low(20, 0, root(20), 28, dive=0)
    for b in range(22, 30):
        for a in (2, 6, 10, 14): low(b, a, root(b), 1.9, "fuzz_bass", 1.); low(b, a + 1, min(48, root(b) + 12), .8, "fuzz_bass", .8, g=.6)
    for b in range(30, 38):
        r = root(b); w = [((0, 5.8, "shear", 0), (6, 3.8, "mandible", 0), (10, 5.8, "shear", 7)), ((0, 2.8, "mandible", 0), (3, 2.8, "mandible", 0), (6, 3.7, "shear", 0), (10, 2.8, "mandible", -5), (13, 2.8, "shear", 12))][b % 2]
        for a, d, i, v in w: low(b, a, r, d, i, .95, v)
    for b in range(44, 60):
        if b >= 58: continue
        for a in (2, 6, 10, 14): low(b, a, root(b), 1.9, "organ" if b < 52 else "fuzz_bass", 1., g=1. if b < 52 else .9)
    return p


# ---- drums
def tops():
    p = P("tops", loose=1.); R = rng("tops", 8); h = lambda b, a, name, g, pan=0., v=None: p.put(sec(b, a), kit.hit(name, int(R.integers(4)) if v is None else v), g * R.uniform(.93, 1.05), pan)
    for b in range(4, 20):
        h(b, 8, "clap", .8); h(b, 8, "rim", .4, .3)
        skip = b % 4 == 3
        for a in range(0, 16, 2):
            if skip and a in (10, 12, 14): continue
            h(b, a, "hat", .32 if a % 4 == 0 else .22, .2)
        if skip:                                                              # the hat roll
            for a in np.r_[np.arange(10, 12, 1 / 3), np.arange(12, 14, .5), np.arange(14, 16, .25)]: h(b, a, "hat", .14 + .03 * (a - 10), .5 * np.sin(2 * a), 0)
        if b % 2: h(b, 6, "open", .24, -.3)
        if b % 4 == 1: h(b, 13, "perc", .25, -.5); h(b, 14.5, "perc", .2, .5)
    for j, a in enumerate(np.r_[np.arange(0, 8, 2), np.arange(8, 16, 1), np.arange(16, 24, .5), np.arange(24, 28, .25)]): h(20, a, "snare2", .22 + .5 * (a / 28) ** 1.6, 0, j % 4)
    for b in [*range(22, 30), *range(44, 60)]:
        for a in (4, 12): h(b, a, "clap", .62); h(b, a, "snare", .5)
        for a in (2, 6, 10, 14): h(b, a, "open", .42, -.15)
        for a in range(1, 16, 2): h(b, a, "hat", .16, .4)
    for b in (4, 22, 30, 44, 52, 60): h(b, 0, "crash", .6, .2)
    return p


def chops():
    p = P("chops")
    for lo, hi, g, cuts in ((26, 30, .45, breaks(seed=3, kit=0, wild=.6, hold=.4, bars=4)), (30, 38, 2.5, breaks(seed=21, kit=1, wild=1., hold=.25, bars=4, step=1)), (44, 52, .5, breaks(seed=8, kit=0, wild=.4, hold=.6, bars=4)), (52, 60, .8, breaks(seed=13, kit=1, wild=.9, hold=.4, bars=4, step=1))):
        for b in range(lo, hi):
            for a, d, v in cuts(b - lo): p.put(sec(b, a), kit.chop(v["chop"], v["index"], round(d * U, 5), v["pitch"], v["rev"]), v["v"] * g, v.get("pan", 0))
    a = p.a[:p.n]; w = slice(int(sec(30) * S), int(sec(38) * S)); x = a[w]; a[w] = over(x, lambda q: np.tanh(2.2 * q), 2)[:len(x)]; return p


# ---- colour
def candy():
    """Bells and plucks."""
    p = P("candy", loose=2.)
    def arp(b, inst, g, steps, up=12, pan=.4):
        c = sorted(tones(b)); k = 0
        for i, a in enumerate(steps): m = c[(i * 3 + b) % 4] + up; x = note(inst, m, .22, .8, 0, i % 5); p.put(p.sec(b * 4 + a / 4), x, g, pan * (-1) ** i); p.log.append((b * 4 + a / 4, m, .2, inst))
    for b in range(0, 4): arp(b, "music_box", .8, range(0, 16, 2), 12 if b < 2 else 24 - 12 * (max(tones(b)) + 24 > 88))
    for b in range(4, 12):
        for m in [tones(b)] if b % 2 == 0 else []: p.chord("vibes", b * 4, tones(b), 5, .7, 1.6, 30, wide=.7)
        arp(b, "music_box", .9, (6, 9, 12, 14) if b % 2 else (3, 11))
    for b in range(12, 20):
        if b % 2 == 0: p.chord("tine", b * 4, tones(b), 3.4, .7, 1.6, 18); p.chord("tine", b * 4 + 4.75, tones(b), 2, .6, 1.4, 18, up=True)
        if b % 2: arp(b, "kalimba", 1., (4, 6, 9, 12, 14))
    for b in range(22, 30): arp(b, "blip", .7, range(16), 24, .7)
    for b in range(30, 38): arp(b, "music_box", .6, (0, 3, 6, 8, 11, 14), 12)
    for b in range(40, 44, 2): p.chord("piano", b * 4, [root(b) + 12] + tones(b), 7.4, .45, 1.2, 60, wide=.4)
    for b in range(44, 60):
        for a in ((2, 6, 10, 14) if b % 2 == 0 else (2, 5, 8, 11, 14)): p.chord("piano", b * 4 + a / 4, tones(b) + [tones(b)[0] + 12], .3, .9, .9, 3, wide=.5)
        if b >= 52: arp(b, "blip", .55, range(16), 24, .7)
    for i, (a, m) in enumerate(((0, 79), (4, 74), (8, 71), (12, 67))): p.put(sec(60, a), note("glass", m + LOW, .3, .7, 0, i), .7)
    return p


def walls():
    p = P("walls"); g8 = lambda b: 3.9
    def saw(b, g, pat): 
        for a, d in pat: p.chord("saw_chord", b * 4 + a / 4, tones(b) + [tones(b)[0] - 12 if tones(b)[0] >= 57 else tones(b)[1]], d / 4, .85, g, 0, wide=.8)
    for b in range(0, 4, 2): p.chord("wide_pad", b * 4, tones(b), 7.8, .5, .5, 0)
    for b in range(4, 20, 2): p.chord("wide_pad" if b < 12 else "choir", b * 4, tones(b), 7.8, .6, 1.1, 0)
    p.chord("saw_chord", 80, tones(20), 7, .6, .6, 0)
    for b in range(22, 30): saw(b, 1.1, ((0, 2.8), (3, 2.8), (6, 1.8), (8, 1.8), (10, 2.8), (13, 2.8)) if b % 2 == 0 else ((0, 2.8), (3, 2.8), (6, 5.5), (12, 1), (13, 1), (14, 1), (15, 1)))
    for b in range(30, 38, 2): p.chord("choir", b * 4, tones(b), 7.8, .9, 1.5, 0)
    for b in range(44, 60): saw(b, 1., ((0, 7.8), (8, 7.6)) if b < 52 else ((0, 2.8), (3, 2.8), (6, 3.6), (10, 2.8), (13, 2.8)))
    p.chord("saw_chord", 240, tones(60), 3.5, .8, .8, 0, wide=.8); return p


def lead():
    p = P("lead"); 
    for i in range(4): p.tune("lead_sun", [((22 + 2 * i) * 4 + a / 4, m + LOW, d / 4) for a, m, d in HOOK[4 + i][1]], .85, .6, .15, slide=.4)
    for b0 in (44, 52):                                                       # answers her in the gaps
        for i in range(4):
            b = b0 + 2 * i; c = sorted(tones(b)); up = [c[1] + 12, c[2] + 12, c[3] + 12, c[2] + 12, c[1] + 12, c[0] + 12]; p.tune("lead_sun", [(b * 4 + a / 4, m, d / 4) for (a, d), m in zip(((20, 2), (22, 2), (24, 3), (27, 2), (29, 1), (30, 2)), up)], .85, .8, -.2, slide=.4)
    for i in range(4): p.tune("lead_far", [((30 + 2 * i) * 4 + a / 4, m + LOW, d / 4) for a, m, d in HOOK[i][1]], .8, 1.1, 0)
    return p


def junk():
    """Everything a dying computer says."""
    p = P("junk"); R = rng("junk", 2)
    def beep(f, d, g=1., pan=0.): t = tm(d); p_ = lambda at: p.put(at, np.sign(sin(f * t)) * .25 * ease(t / .002) * ease((d - t) / .004), g, pan); return p_
    for i, f in enumerate((523.25, 659.25, 783.99, 1046.5)): beep(f, .09)(sec(0, i * 2))
    t = tm(sec(2)); p.put(sec(2), bp(noise(R, len(t), 2), 500, 4000) * (.02 + .5 * (t / t[-1]) ** 3)[:, None], .35)
    for b, L in ((11, 1), (20, 1.75), (29, 1), (43, 1), (51, 1)): t = tm(sec(L)); u = t / t[-1]; p.put(sec(b), move(noise(R, len(t), 2), 400 + 8000 * u ** 2, 1.5, 1) * (u ** 2 * np.minimum(1, (1 - u) / .01))[:, None], .9)
    for b in (4, 22, 30, 44, 52): t = tm(2.4); p.put(sec(b), np.tanh(2 * sin(phase(36 + 130 * np.exp(-t / .06))) * np.exp(-t / .5)) * ease(t / .003), .5)
    for b in range(31, 38, 2):                                                # modem screams
        for j in range(8): beep(float(R.choice([1200, 2200, 980, 1650, 2100])), U * .9, .3, R.uniform(-.8, .8))(sec(b, 8 + j))
    for i in range(3): beep(880, .16, .8)(sec(39, 6) + i * .24)
    return p


# ---- cuts that hit every part at once: (bar, step, steps, kind, slice)
CUTS = [(7, 12, 4, "loop", 1), (11, 14, 2, "hole", 0), (15, 12, 4, "loop", .5), (19, 8, 8, "stop", 0), (21, 12, 4, "hole", 0), (25, 12, 4, "loop", 1), (29, 14, 2, "hole", 0), (33, 8, 4, "loop", .5), (33, 12, 4, "back", 0), (35, 12, 4, "loop", .25), (37, 12, 4, "loop", .5),
        (38, 0, 20, "freeze", .5), (39, 4, 12, "hole", 0), (47, 12, 4, "loop", 1), (51, 14, 2, "hole", 0), (55, 8, 8, "loop", 2), (61, 4, 12, "stop", 0)]
def cut(a, name=""):
    for b, st, n, kind, q in CUTS:
        i, j = round(sec(b, st) * S), round(sec(b, st + n) * S); x = a[i:j]; L = len(x); f = lambda z, w=96: z * np.minimum(1, np.minimum(np.arange(len(z)), np.arange(len(z))[::-1]) / w)[:, None]
        if kind == "hole" and name == "junk": continue
        if kind == "hole": x *= np.maximum(0, 1 - np.arange(L) / 300)[:, None]
        elif kind == "back": x[:] = f(x[::-1].copy())
        elif kind == "stop":
            v = np.linspace(1, 0, L) ** .8; g = np.cumsum(v); g = g.clip(0, L - 1.01); k = g.astype(int); w = (g - k)[:, None]; x[:] = (x[k] * (1 - w) + x[k + 1] * w) * ease(np.arange(L)[::-1] / (.12 * L))[:, None]
        else:
            k = round(q * U * S); src = (a[i - k:i] if kind == "freeze" else x[:k]).copy(); src = f(src, 48); m = -(-L // k); x[:] = np.tile(src, (m, 1))[:L]; x[-96:] *= np.linspace(1, 0, 96)[:, None]
    return a


#              level rank send duck low give body
SET = dict(girl=(4.5, 1, .035, 0, 170), kicks=(0, 1, .015, 0, 27), bass=(-2.5, 2, .02, .6, 28, 4., 3.), echo=(-5, 3, .12, .2, 250), lead=(-4.5, 3, .25, .35, 200, 7.), candy=(-3.5, 3, .25, .35, 200, 8.), walls=(-1.5, 4, .22, .7, 180, 8.), tops=(-.5, 3, .07, .1, 300), chops=(-.5, 3, .08, .3, 200), junk=(-9, 4, .15, .2, 30))
def one(name):
    p = globals()[name](); cut(p.a, name); return name, p.a, p.log, HITS


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool: got = {n: (a, l, k) for n, a, l, k in pool.map(one, SET)}
    class N: pass
    ps = []
    for n in SET: q = N(); q.name, q.log = n, got[n][1]; ps.append(q)
    c = clashes(ps, .4); print("clashes:", len(c), c[:30])
    inside = lambda s: any(sec(b, a) < s < sec(b, a + n) for b, a, n, *_ in CUTS)
    mix({n: Track(got[n][0], *s) for n, s in SET.items()}, OUT / "BABY BLUESCREEN", [k for k in got["kicks"][2] if not inside(k[0])], -8.5, dict(seconds=1.5, size=.8, bass=.7, air=.8, lo=300, hi=10000), glue=.08, seconds=BARS * 4 * T, title="BABY BLUESCREEN", tail=1.5, sections=[(n, a * 4 * T, z * 4 * T) for n, a, z in FORM])
