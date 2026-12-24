"""ROOT ACCESS. 132 BPM bass house, F minor, with a fox rapping over it."""
import os, sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[2] / "engine"), str(Path(__file__).resolve().parent)]; sys.dont_write_bytecode = True
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
import kit
from bank import note
from instruments import over
from mix import Track, mix
from pattern import breaks, rng
from play import Part, bend, clashes
from voices import S, bp, ease, hp, hz, lp, move, noise, phase, sin, tm
from words import HEY, HOOK, V1, V2, notes
if os.environ.get("SINGER"): sys.path.insert(0, os.environ["SINGER"]); from singer import sing
else: from voice import sing
BPM, BARS = 132, 46; T = 60 / BPM; U = T / 4; OUT = Path(__file__).resolve().parent / "build"
FORM = [("knock", 0, 4), ("verse", 4, 12), ("hook", 12, 16), ("drop", 16, 24), ("verse 2", 24, 32), ("hook 2", 32, 36), ("drop 2", 36, 44), ("out", 44, 46)]
P = lambda name, **k: Part(BPM, BARS * 4 + 4, name, **{**dict(loose=0.), **k}); sec = lambda b, a=0.: (b * 16 + a) * U
CH = dict(f=(29, [56, 60, 63, 67]), D=(37, [56, 60, 61, 65]), b=(34, [56, 58, 61, 65]), c=(36, [55, 58, 60, 65]))
def prog(b): return "fDbc"[b % 4] if 12 <= b < 16 or 32 <= b < 44 and b < 36 or 36 <= b < 44 else "ffbc"[b // 2 % 4] if 24 <= b < 32 else "f"
root = lambda b: CH[prog(b)][0]; tones = lambda b: CH[prog(b)][1]


# ---- the fox
RAP = dict(glide=.07, scoop=.4, vib=.12, talk=.8, flat=.2, bright=2.1, clear=.5)
CHOP = dict(glide=.04, scoop=.4, vib=.12, talk=2.2, flat=.3, bright=1.7)           # the cut up voice in the drops
import json; PICKS = json.loads((Path(__file__).resolve().parent / "takes.json").read_text())      # which of many takes the private singer uses for each line
NEW = dict(sung=True, crisp=.6, clear=.6, mouth=dict(tight=.8, wide=0., sharp=0.))
ROOTS = ["r uw t pau ae k s eh s", "r uw t ae k s eh s", "r uw d ae k s eh s", "r uw pau t ae k s eh s", "r uh t pau ae k s eh s"]
def cap(x):
    """No t or k louder than the vowels: turn down the few milliseconds that spike."""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d; e = maximum_filter1d(abs(hp(x, 2800, 2)), 145); v = np.sqrt((x[abs(x) > .02] ** 2).mean()); return x * uniform_filter1d(np.minimum(1, 2.2 * v / np.maximum(e, 1e-6)), 97).astype("f4")
ENDS = {"one click and the whole thing crashes": ("w ah n k l ih k ae n d dh ah hh ow l th ih ng k r ae sh ih z s", 4.)}
def hiss(x, a, db):
    """Lift the s that ends a line, only where it is hiss and no vowel. a: where the last syllable starts."""
    from scipy.ndimage import uniform_filter1d; h = uniform_filter1d(hp(x, 4000, 2) ** 2, 960); w = uniform_filter1d(x ** 2, 960) + 1e-9; on = ease((h / w - .35) / .25) * (np.arange(len(x)) > a + 4800); return (x * 10 ** (db * uniform_filter1d(on, 960) / 20)).astype("f4")
@lru_cache(None)
def line(text, flow, spell=None, **k):
    o = PICKS.get(f"{text}|{flow}", 0); o, w = o if isinstance(o, list) else (o, 0); spell = spell.replace(ROOTS[0], ROOTS[w]) if spell else None
    end = ENDS.get(text); spell = spell or (end and end[0]); t, x = sing(text, [(a * U + 1., m, d * U * .96) for a, m, d in notes(flow)], spell=spell, **{**k, **NEW, "other": o}); x = cap(x); return t, hiss(x, int((1 + notes(flow)[-1][0] * U - t) * S), end[1]) if end else x
def crush(x, rate, bits): k = int(S / rate); return np.round(np.repeat(x[::k], k, 0)[:len(x)] * 2 ** bits) / 2 ** bits
def girl():
    p = P("girl")
    def say(b, l, g=1., wide=0., low=0., high=0., **k):
        k = {**RAP, **k}; lay = lambda x, t, g_, pan=0.: p.put(sec(b) - 1 + t, x, g * g_, pan); t, x = line(*l, **k); lay(x, t, 1.)
        for a, m, d in notes(l[1]): p.log.append((b * 4 + a / 4, m, d / 4 * .9, "girl"))
        if low: t, y = line(*l, **{**k, "octave": -1, "head": .92, "seed": 7}); lay(hp(crush(np.tanh(3 * y / (abs(y).max() + 1e-9)) * .3, 11000, 5), 160), t, low)      # a machine under her saying the same thing
        if high: t, y = line(*l, **{**k, "octave": 1, "head": 1.08, "breath": 1.3, "seed": 9}); lay(y, t, high, .2)
        if wide:
            for s in (-1, 1): t, y = line(*l, **{**k, "cents": 11 * s, "seed": 20 + s, "head": 1. + .025 * s}); lay(y, t + .008 + .004 * s, wide, .85 * s)
    say(1, HEY, .8)
    for i, l in enumerate(V1): say(4 + i, l, 1., wide=.2 if i in (3, 7) else 0, low=.12 if i % 2 else .05)
    for i, l in enumerate(V2): say(24 + i, l, 1., wide=.2 if i in (3, 7) else 0, low=.12)
    for c in (12, 32, 40):
        for i, l in enumerate(HOOK): say(c + i, l, 1., wide=.36, low=.2, high=.12 if c > 12 else 0, glide=.06, talk=.5, vib=.35, scoop=1.2)
    return p


def echo():
    """What the machine does with her voice."""
    p = P("echo"); R = rng("root echo", 2)
    def bit(l, k, long=2., shift=0, how=CHOP):
        t, x = line(*l, **how); a = notes(l[1])[k][0]; i = int((1 + a * U - t) * S) - 700; y = x[max(0, i):i + int(long * U * S * 2 ** (shift / 12))]
        if shift: q = np.arange(0, len(y) - 1, 2 ** (shift / 12)); y = np.interp(q, np.arange(len(y)), y)
        y = y.copy(); n = min(len(y) // 4, 400); y[:100] *= np.linspace(0, 1, 100); y[-n:] *= np.linspace(1, 0, n); return y
    for c, V in ((4, V1), (24, V2)):
        for i, l in enumerate(V):
            n = len(notes(l[1])) - 1
            if i % 2: [p.put(sec(c + i, 14.5 + j * .5), crush(bit(l, n, .48, 12, RAP), 9000, 5), .6, (-.7, .7, -.7)[j]) for j in range(3)]
            elif i: p.put(sec(c + i, 14), hp(bit(l, n, 2., 0, RAP), 700), .4, .6)
    H = HOOK[0]                                                              # root, ac, cess
    CUT = [[(0, 0, 2, 0), (3, 1, 1, 0), (4, 2, 1.8, 0), (6, 0, 1, 12), (7, 0, 1, 12), (10, 1, 1, 0), (11, 2, 2, 0), (14, 2, 1, 12), (15, 2, 1, 7)],
           [(0, 0, 2, 0), (3, 1, 1, 0), (4, 2, 1.8, 0), (8, 0, .9, 0), (9, 0, .9, 0), (10, 0, .9, 5), (11, 0, .9, 7), (12, 2, 3, -12)]]
    for c, g in ((16, 1.45), (36, .9)):
        for b in range(c, c + (8 if c == 16 else 4)):
            if b % 4 == 3 and c == 16: x = bit(HOOK[3], 9, 2, 0); [p.put(sec(b, a), bit(HOOK[3], (0, 3, 6, 9)[j % 4], .95, s), g, (-.5, .5)[j % 2]) for j, (a, s) in enumerate(((0, 0), (2, 0), (3, 12), (6, 0), (7, 0), (8, 12), (10, 0), (12, 0), (13, 5), (14, 7), (15, 12)))]; continue
            for a, k, d, s in CUT[b % 2]: p.put(sec(b, a), crush(bit(H, k, d, s), 16000, 7), g, 0 if a < 5 else (-.5, .5)[a % 2])
    for b in (15, 35):
        for j in range(8): p.put(sec(b, 14 + j / 4), bit(H, 0, .24, 2 * j), .4 + .05 * j, .8 * (-1) ** j)
    t, x = line(*HEY, **CHOP); p.put(sec(44, 4) - 1 + t, crush(x, 8000, 5), .9); return p


# ---- low end
HITS = []
@lru_cache(None)
def thump(v=0):
    t = tm(.3); s = sin(phase(47 + 190 * np.exp(-t / .018) + 1500 * np.exp(-t / .0014))); x = np.tanh(2.6 * s) * np.exp(-t / .12); x = x + .35 * lp(hp(over(s, lambda q: np.tanh(9 * q)), 160), 4500) * np.exp(-t / .045); return x * ease(t / .0005) * ease((t[-1] - t) / .03)
def kicks():
    p = P("kicks")
    def hit(b, a, g=1.): p.put(sec(b, a), thump(), g); HITS.append((sec(b, a), g))
    for b in range(4, 44):
        if b in (15, 35): st = (0, 4, 8)
        elif b in (14, 34): st = (0, 4, 8, 10, 12, 14)
        elif 24 <= b < 30: st = (0, 7, 10) if b % 2 else (0, 3, 10)
        elif b in (23, 43): st = (0, 4, 8, 11, 14)
        else: st = (0, 4, 8, 12)
        for a in st: hit(b, a)
    hit(44, 0); return p


def bass():
    p = P("bass")
    def low(b, a, m, d, inst, v=0, g=1., dive=0, ms=80):
        x = note(inst, m, round(d * U, 5), .95, v, int(a) % 5); x = bend(x, dive, ms) if dive else x; p.put(sec(b, a), x, g); p.log.append((b * 4 + a / 4, m, d / 4, inst))
    for b in range(4, 12):                                                   # it answers in the holes she leaves
        for a, d, m in (((2, 1.6, 29), (6, 1.6, 29), (10, 1.6, 29), (13, .9, 41), (14, 1.8, 32)) if b % 2 else ((2, 1.6, 29), (6, 1.6, 29), (10, 1.6, 29), (14, 1.6, 29))): low(b, a, m, d, "acid" if a < 13 else "mandible", 0, .9)
    for b in [*range(12, 16), *range(32, 36)]: low(b, 0, root(b), 14 if b % 4 == 3 else 15.5, "reese", 0, .8)
    W = [[(2, 1.8, 29, "mandible", 0, 0), (6, .9, 29, "shear", 0, 0), (7, .9, 41, "shear", 0, 0), (10, 1.8, 29, "mandible", 1, 0), (13, 2.8, 32, "shear", 1, 5)],
         [(1, .9, 29, "shear", 2, 0), (2, 1.8, 29, "mandible", 0, 0), (5, 2.8, 30, "snarl", 0, -5), (9, .9, 29, "shear", 0, 0), (10, 1.8, 41, "mandible", 2, 0), (14, 1.8, 34, "shear", 0, -7)],
         [(2, 1.8, 29, "mandible", 0, 0), (6, .9, 29, "shear", 0, 0), (7, .9, 41, "shear", 0, 0), (9, .66, 29, "snarl", 0, 0), (9.67, .66, 32, "snarl", 0, 0), (10.33, .66, 34, "snarl", 0, 0), (11, 4.5, 29, "mandible", 1, 7)],
         [(2, 1.8, 36, "shear", 0, 0), (6, 1.8, 34, "shear", 1, 0), (10, 1.8, 32, "mandible", 0, 0), (13, .9, 30, "mandible", 0, 0), (14, 1.8, 29, "shear", 2, 12)]]
    for b in range(16, 24): [low(b, a, m, d, i, v, 1.4, dv) for a, d, m, i, v, dv in W[b % 4]]
    for b in range(24, 30):                                                  # an 808 while she speeds up
        r = root(b)
        for a, d, dv in (((0, 6.4, 0), (7, 2.8, 0), (10, 5.8, 12)) if b % 2 else ((0, 2.8, 0), (3, 6.4, 0), (10, 5.8, -5))): low(b, a, r, d, "long_808", 0, 1.1, dv, 110)
    for b in (30, 31): [low(b, a, root(b), 1.6, "fuzz_bass", 0, .8) for a in (2, 6, 10, 14)]
    for b in range(36, 44):
        s = root(b) - 29
        for a, d, m, i, v, dv in W[(0, 1, 0, 2)[b % 4]]: m = m + s; low(b, a, m if m <= 48 else m - 12, d, i, v, 1.3, dv)
    low(44, 0, 29, 14, "long_808", 0, 1.1); return p


# ---- drums
def tops():
    p = P("tops", loose=1.); R = rng("root tops", 1); h = lambda b, a, name, g, pan=0., v=None: p.put(sec(b, a + (.18 if a % 2 == 1 else 0)), kit.hit(name, int(R.integers(4)) if v is None else v), g * R.uniform(.93, 1.05), pan)
    for b in range(2, 44):
        if b in (15, 35): continue
        if 24 <= b < 30:
            h(b, 8, "snare", .75); h(b, 8, "clap", .6)
            for a in range(0, 16, 2): h(b, a, "hat", .3 if a % 4 == 0 else .2, .2)
            if b % 2: [h(b, a, "hat", .2, .6 * np.sin(3 * a), 0) for a in (12.33, 12.67, 13, 13.33, 13.67, 14.25, 14.5, 14.75)]
            continue
        for a in (2, 6, 10, 14): h(b, a, "open", .4 if b >= 4 else .2, -.1)
        if b < 4: continue
        for a in (4, 12): h(b, a, "clap", .75); h(b, a, "snare2", .3)
        for a in range(1, 16, 2): h(b, a, "shaker", .2, .4)
        if b % 4 == 3: h(b, 11, "rim", .4, -.4); h(b, 14, "tom", .35, .3, 2); h(b, 15, "tom", .35, .4, 1)
        elif b >= 16: h(b, 7, "perc", .25, .5); h(b, 11, "rim", .28, -.5)
    for b in (14, 34): [h(b, a, "snare2", .12 + .03 * a, 0, int(a) % 4) for a in np.r_[np.arange(0, 8, 1), np.arange(8, 16, .5)]]
    for b in (4, 16, 24, 36, 40, 44): h(b, 0, "crash", .55, .2)
    return p


def chops():
    p = P("chops"); c = breaks(seed=17, kit=1, wild=.8, hold=.5, bars=4, step=1)
    for b in range(36, 44):
        for a, d, v in c(b - 36): p.put(sec(b, a), kit.chop(v["chop"], v["index"], round(d * U, 5), v["pitch"], v["rev"]), v["v"], v.get("pan", 0))
    return p


# ---- colour
def synths():
    p = P("synths")
    for b in range(4, 12): [p.chord("stab", b * 4 + a / 4, tones(b)[:3], .3, .8, .7, 2, wide=.6) for a in ((3, 11) if b % 2 else (7,))]
    for b in [*range(12, 16), *range(32, 36)]: [p.chord("saw_chord", b * 4 + a / 4, tones(b), d / 4, .75, .9, 0, wide=.8) for a, d in ((0, 2.8), (3, 2.8), (6, 3.8), (10, 2.8), (13, 1 if b % 4 == 3 else 2.8))]
    for b in range(16, 24): [p.chord("stab", b * 4 + a / 4, tones(b)[1:], .3, .9, 1., 2, wide=.7, var=1) for a in ((3, 9) if b % 2 == 0 else (0, 11))]
    for b in range(24, 32, 2): p.chord("wide_pad", b * 4, tones(b), 7.8, .5, .8, 0)
    for b in range(36, 44): [p.chord("saw_chord", b * 4 + a / 4, tones(b), d / 4, .9, 1.1, 0, wide=.85) for a, d in ((0, 2.8), (3, 2.8), (6, 3.8), (10, 2.8), (13, 2.8))]
    p.chord("saw_chord", 176, tones(44), 3.5, .8, .8, 0, wide=.8); return p


def blips():
    """The riff: something small trying every password."""
    p = P("blips"); F5 = [65, 72, 68, 77, 75, 72, 80, 77]
    for b in range(0, 44):
        if b in (15, 35): continue
        thin = 4 <= b < 12 or 24 <= b < 32; c = sorted(tones(b))
        for a in ((0, 3, 6, 10, 12) if thin else range(16)):
            m = F5[(a * 3 + b) % 8] if b < 12 or 16 <= b < 24 else c[(a * 3 + b) % 4] + 12 + 12 * (a % 4 == 3); p.put(sec(b, a), note("blip", m, .14, .5 + .4 * (a % 4 == 0), 0, a % 5), .4 if thin else .7, .6 * np.sin(1.9 * a)); p.log.append((b * 4 + a / 4, m, .1, "blip"))
    return p


def lead():
    p = P("lead")
    for b in range(36, 44): p.tune("lead_sun", [(b * 4 + a / 4, m + 12, d / 4) for a, m, d in ([(0, 60, 2), (3, 63, 2), (6, 65, 3), (10, 63, 2), (13, 60, 3)], [(0, 61, 2), (3, 65, 2), (6, 68, 3), (10, 65, 2), (13, 63, 3)], [(0, 61, 2), (3, 65, 2), (6, 70, 3), (10, 68, 2), (13, 65, 3)], [(0, 67, 2), (3, 70, 2), (6, 72, 3), (10, 70, 2), (13, 67, 3)])[b % 4]], .85, .8, .1, slide=.4)
    return p


def junk():
    p = P("junk"); R = rng("root junk", 5)
    def beep(at, f, d, g=1., pan=0.): t = tm(d); p.put(at, np.sign(sin(f * t)) * .25 * ease(t / .002) * ease((d - t) / .004), g, pan)
    for i, a in enumerate((0, 3)): t = tm(.12); [p.put(sec(b, a), lp(noise(R, len(t), 2), 900) * np.exp(-t / .02)[:, None] + (sin(170 * t) * np.exp(-t / .03))[:, None], 1.6) for b in (0, 2)]     # knock knock
    for j in range(8): beep(sec(3, 8 + j), (698.5, 830.6, 1046.5, 1396.9)[int(R.integers(4))], U * .8, .3, .6 * (-1) ** j)
    for b, L in ((3, 1), (14, 1.85), (23, 1), (34, 1.85)): t = tm(sec(L)); u = t / t[-1]; p.put(sec(b), move(noise(R, len(t), 2), 400 + 8000 * u ** 2, 1.5, 1) * (u ** 2 * np.minimum(1, (1 - u) / .01))[:, None], .9)
    for b in (4, 16, 36): t = tm(2.2); p.put(sec(b), np.tanh(2 * sin(phase(34 + 130 * np.exp(-t / .06))) * np.exp(-t / .5)) * ease(t / .003), .5)
    beep(sec(45, 0), 1396.9, .1, .6); beep(sec(45, 2), 698.5, .25, .6); return p


CUTS = [(11, 12, 4, "loop", 1), (15, 15, 1, "hole", 0), (19, 12, 4, "loop", .5), (23, 12, 4, "stop", 0), (27, 12, 4, "loop", 2), (35, 15, 1, "hole", 0), (39, 14, 2, "loop", .5), (43, 8, 8, "loop", 1)]
def room(a, name):
    """In the verses the noisy parts lose the range her consonants live in."""
    if name not in ("bass", "tops", "synths", "blips", "echo"): return
    for b, e in ((4, 12), (24, 32)):
        i, j = round(sec(b) * S), round(sec(e) * S); x = a[i:j]; w = (np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / (.02 * S)).clip(0, 1)[:, None]
        x -= (.6 if name in ("bass", "tops") else .45) * w * hp(x, 1800, 1)
def cut(a, name):
    if name == "girl": return
    for b, st, n, kind, q in CUTS:
        i, j = round(sec(b, st) * S), round(sec(b, st + n) * S); x = a[i:j]; L = len(x)
        if kind == "hole": x *= np.maximum(0, 1 - np.arange(L) / 300)[:, None]
        elif kind == "stop":
            v = np.linspace(1, 0, L) ** .8; g = np.cumsum(v).clip(0, L - 1.01); k = g.astype(int); w = (g - k)[:, None]; x[:] = (x[k] * (1 - w) + x[k + 1] * w) * ease(np.arange(L)[::-1] / (.12 * L))[:, None]
        else: k = round(q * U * S); z = x[:k].copy(); z *= np.minimum(1, np.minimum(np.arange(k), np.arange(k)[::-1]) / 48)[:, None]; x[:] = np.tile(z, (-(-L // k), 1))[:L]; x[-96:] *= np.linspace(1, 0, 96)[:, None]


#              level rank send duck low give body
SET = dict(girl=(3.8, 1, .02, 0, 150), kicks=(0, 1, .01, 0, 27), bass=(-1., 2, .015, .65, 28, 5., 3.), echo=(-1, 2, .06, .15, 200), lead=(-5, 3, .2, .4, 200, 7.), synths=(-3, 4, .16, .65, 180, 8.), blips=(-9, 4, .2, .3, 300, 8.), tops=(-2, 3, .05, .1, 300), chops=(-5, 3, .06, .3, 220), junk=(-9, 4, .12, .2, 30))
def one(name): p = globals()[name](); room(p.a, name); cut(p.a, name); return name, p.a, p.log, HITS


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool: got = {n: (a, l, k) for n, a, l, k in pool.map(one, SET)}
    class N: pass
    ps = []
    for n in SET: q = N(); q.name, q.log = n, got[n][1]; ps.append(q)
    c = clashes(ps, .4); print("clashes:", len(c), c[:20]); inside = lambda s: any(sec(b, a) < s < sec(b, a + n) for b, a, n, *_ in CUTS)
    mix({n: Track(got[n][0], *s) for n, s in SET.items()}, OUT / "ROOT ACCESS", [k for k in got["kicks"][2] if not inside(k[0])], -8.3, dict(seconds=1.2, size=.7, bass=.7, air=.8, lo=300, hi=10000), glue=.08, seconds=BARS * 4 * T, title="ROOT ACCESS", tail=1.5, sections=[(n, a * 4 * T, z * 4 * T) for n, a, z in FORM])
